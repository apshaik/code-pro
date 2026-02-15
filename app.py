import streamlit as st
import asyncio
from pydantic import SecretStr
from langchain_community.document_loaders import PyPDFLoader
from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.chat_models import init_chat_model

# --- 1. Page Configuration ---
st.set_page_config(page_title="2026 RAG + MCP Agent", layout="wide", initial_sidebar_state="expanded")
st.title("🤖 Hybrid RAG + ⚡ MCP Agent")

# --- 2. Sidebar: Model & Provider Configuration ---
with st.sidebar:
    st.header("LLM Settings")
    provider = st.selectbox("Select Provider", ["Ollama", "OpenAI"])
    
    if provider == "OpenAI":
        api_key = st.text_input("OpenAI API Key", type="password")
        model_name = "gpt-4o"
        # Use OpenAI Embeddings for OpenAI LLM
        embed_model = OpenAIEmbeddings(api_key=SecretStr(api_key)) if api_key else None
    else:
        api_key = None
        model_name = "llama3.1"
        # Local Embeddings for Ollama
        embed_model = OllamaEmbeddings(model="nomic-embed-text")

    st.divider()
    st.header("Knowledge Base")
    uploaded_file = st.file_uploader("Upload PDF (Auto-Indexes)", type="pdf")

# --- 3. Initialize Unified Chat Model (2026 Standard) ---
try:
    llm = init_chat_model(
        model_name,
        model_provider=provider.lower(),
        api_key=api_key if provider == "OpenAI" else None,
        temperature=0
    )
except Exception as e:
    st.error(f"Failed to initialize LLM: {e}")
    st.stop()

# --- 4. MCP Tool Function (2026 Session-Based API) ---
async def fetch_mcp_data():
    """Connects to a local MCP server using the 2026 session-based API."""
    try:
        mcp_client = MultiServerMCPClient({
            "system_monitor": {
                "transport": "stdio",
                "command": "uv",
                "args": ["run", "mcp_server.py"]
            }
        })
        # 2026 API: Use session manager instead of direct client context
        async with mcp_client.session("system_monitor") as session:
            result = await session.call_tool("get_system_status", arguments={})
            if hasattr(result, 'content') and len(result.content) > 0:
                content = result.content[0]
                text_content = getattr(content, 'text', None)
                if isinstance(text_content, str):
                    return text_content
            return str(result)
    except Exception as e:
        return f"MCP Status: Offline. (Error: {e})"

# --- 5. Automatic Indexing Logic ---
if uploaded_file is not None and embed_model is not None:
    file_id = f"{uploaded_file.name}_{uploaded_file.size}_{provider}"
    
    if "last_processed_file" not in st.session_state or st.session_state.last_processed_file != file_id:
        with st.sidebar:
            with st.status("🚀 Auto-Indexing Knowledge...") as status:
                with open("temp_kb.pdf", "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                loader = PyPDFLoader("temp_kb.pdf")
                docs = loader.load()
                splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
                splits = splitter.split_documents(docs)
                
                # Store in Vector DB
                st.session_state.vectorstore = Chroma.from_documents(
                    documents=splits, 
                    embedding=embed_model,
                    persist_directory=f"./chroma_db_{provider.lower()}"
                )
                st.session_state.last_processed_file = file_id
                status.update(label="✅ Ready!", state="complete")

# --- 6. Chat Interface ---
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask about the document or system status..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Synthesizing response..."):
            # A. Retrieve RAG Context
            rag_context = ""
            if "vectorstore" in st.session_state:
                results = st.session_state.vectorstore.similarity_search(prompt, k=3)
                rag_context = "\n".join([r.page_content for r in results])
            
            # B. Retrieve MCP Context
            mcp_context = asyncio.run(fetch_mcp_data())

            # C. Generate Response
            final_prompt = f"""
            SYSTEM: Answer using the contexts below.
            
            DOCUMENT CONTEXT (RAG): {rag_context if rag_context else "None available."}
            REAL-TIME CONTEXT (MCP): {mcp_context}
            
            USER QUESTION: {prompt}
            """
            
            response = llm.invoke(final_prompt).content
            st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})
