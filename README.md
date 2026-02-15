# 🤖 2026 RAG + MCP AI Agent

A next-generation Retrieval-Augmented Generation (RAG) agent built with **Streamlit**, **LangChain**, and **Ollama/OpenAI**. This agent features **Automatic Document Indexing** and real-time system monitoring via the **Model Context Protocol (MCP)**.

## 🚀 Features
- **Dual-Model Support**: Switch between local inference (**Ollama**) and cloud models (**OpenAI**) seamlessly.
- **Auto-Indexing**: PDFs are processed and stored in a **ChromaDB** vector store immediately upon upload.
- **MCP Integration**: Uses the 2026 session-based **MultiServerMCPClient** to fetch live system data (CPU, RAM, etc.) that the LLM can use as real-time context.
- **Modern Stack**: Managed via **uv** for ultra-fast, deterministic performance.

## 🛠️ Installation

### 1. Prerequisite: uv
Ensure you have the [uv package manager](github.com) installed.

### 2. Set Up Environment
```bash
git clone https://github.com/apshaik/mcp-rag-agent
cd rag-mcp-agent

# Sync dependencies
uv sync

# Run 
uv run streamlit run app.py --server.enableCORS=false --server.enableXsrfProtection=false
