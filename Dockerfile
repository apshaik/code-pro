FROM python:3.13-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install uv package manager
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir uv

# Copy project files
COPY . .

# Install Python dependencies using uv
RUN uv sync --frozen

# Expose ports
EXPOSE 8501 5000

# Default command (can be overridden)
CMD ["streamlit", "run", "app.py", "--server.enableCORS=false"]
