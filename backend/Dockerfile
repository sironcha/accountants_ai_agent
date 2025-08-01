FROM python:3.11

WORKDIR /app

# Install system dependencies for FAISS and other libraries
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY . .

RUN pip install --upgrade pip && pip install -r requirements.txt

# Create directories for RAG
RUN mkdir -p vector_index uploads

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
