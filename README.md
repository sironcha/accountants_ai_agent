# 🧠 Accountants AI Agent

A full-stack AI-powered assistant that helps accountants and finance professionals query information, generate insights, and draft content using OpenAI's GPT models. The system features advanced fine-tuning capabilities, document processing with RAG (Retrieval-Augmented Generation), and comprehensive analytics.

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Streamlit     │    │   FastAPI       │    │   PostgreSQL    │
│   Frontend      │◄──►│   Backend       │◄──►│   Database      │
│   (Port 8501)   │    │   (Port 8000)   │    │   (Port 5432)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   OpenAI API    │
                       │   (GPT-4)       │
                       └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   FAISS Vector  │
                       │   Database      │
                       └─────────────────┘
```

## 🧰 Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Frontend | Streamlit | Simple, rapid UI for user interactions |
| Backend | FastAPI | Fast, async API for routing and GPT calls |
| AI Model | OpenAI GPT-4 | Natural language understanding and response |
| Database | PostgreSQL | Store prompts, responses, timestamps, users |
| Vector DB | FAISS | Fast similarity search for document retrieval |
| ORM | SQLAlchemy | Pythonic interaction with the database |
| Container | Docker | Deployment and environment consistency |

## 🚀 Features

### ✅ Core Features

- **AI-Powered Assistant**
  - Natural language query processing
  - Context-aware responses
  - Conversation memory and history
  - User profile management

- **Document Processing & RAG**
  - **Multi-format Support**: PDF, DOCX, TXT, MD files
  - **Intelligent Chunking**: Configurable text splitting with overlap
  - **Semantic Search**: FAISS vector database for fast retrieval
  - **Context Augmentation**: Enhance AI responses with document context
  - **Token Optimization**: GPT-4 tokenizer integration for cost efficiency
  - **Quality Assessment**: Document processing quality metrics

- **Advanced Fine-Tuning System**
  - **Parameter Optimization**: Temperature, max_tokens, top_p, frequency_penalty
  - **Prompt Engineering**: Dynamic template selection based on query type
  - **A/B Testing**: Compare different configurations
  - **Performance Analytics**: Track response quality and optimization metrics
  - **Context Management**: Intelligent conversation history handling

### ✅ Web Interface (Streamlit)

- **Query Interface**
  - Input prompt field with placeholder examples
  - Submit button with loading states
  - Display AI-generated response with metrics
  - Real-time response streaming

- **Analytics Dashboard**
  - Query history with expandable details
  - Performance metrics and charts
  - Response time analysis
  - User activity tracking

- **Document Management**
  - File upload interface (PDF, DOCX, TXT, MD)
  - Processing status and progress indicators
  - Document search and retrieval
  - RAG system statistics

- **System Monitoring**
  - Backend health status
  - Database connectivity
  - API endpoint status
  - Fine-tuning metrics

### ✅ Backend API (FastAPI)

- **AI Endpoints**
  - `/ai/query`: Submit queries with conversation context
  - `/ai/conversations`: Manage conversation sessions
  - `/ai/profiles`: User profile management

- **RAG Endpoints**
  - `/rag/upload`: Basic document upload and processing
  - `/rag/upload-for-fine-tuning`: Enhanced upload with analytics
  - `/rag/search`: Semantic document search
  - `/rag/stats`: RAG system statistics
  - `/rag/sources`: Document source analysis

- **Fine-Tuning Endpoints**
  - `/fine-tuning/experiments`: Manage fine-tuning experiments
  - `/fine-tuning/ab-test`: Run A/B tests
  - `/fine-tuning/optimize`: Parameter optimization

### ✅ Database & Storage

- **PostgreSQL Database**
  - `conversations`: Conversation sessions and history
  - `user_profiles`: User preferences and settings
  - `fine_tuning_experiments`: Experiment tracking
  - `performance_metrics`: Response quality metrics

- **FAISS Vector Database**
  - Document embeddings storage
  - Fast similarity search
  - Metadata tracking
  - Persistent storage

## 📦 Project Structure

```
accountants_ai_agent/
├── backend/
│   ├── main.py                    # FastAPI app with CORS and logging
│   ├── routes/
│   │   ├── ai.py                  # AI query and conversation endpoints
│   │   └── rag.py                 # RAG document management endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── openai.py              # GPT interaction with fine-tuning
│   │   ├── rag.py                 # FAISS vector database service
│   │   ├── document_processor.py  # Document processing with tokenization
│   │   ├── conversation_memory.py # Conversation session management
│   │   ├── cache_service.py       # Response caching service
│   │   └── prompt_engineering.py  # Advanced prompt construction
│   ├── config/
│   │   └── agent_config.py        # Fine-tuning configuration
│   ├── models.py                  # SQLAlchemy models
│   ├── database.py                # DB session/local setup
│   ├── fine_tuning_manager.py     # Fine-tuning experiment management
│   ├── requirements.txt           # Backend dependencies
│   └── Dockerfile
├── frontend/
│   ├── app.py                     # Streamlit UI with comprehensive tabs
│   ├── requirements.txt           # Frontend dependencies
│   └── Dockerfile
├── tests/                         # Test suite
│   ├── test_document_fine_tuning.py
│   ├── test_cache_detection.py
│   └── test_db.py
├── docs/                          # Documentation
│   ├── FINE_TUNING_GUIDE.md
│   ├── DOCUMENT_FINE_TUNING_GUIDE.md
│   ├── CONVERSATION_MEMORY.md
│   └── DEVELOPMENT.md
├── .env                           # Environment variables
├── env.example                    # Environment template
├── docker-compose.yml             # Multi-service orchestration
├── docker-compose.dev.yml         # Development environment
├── dev.sh                         # Development script (Linux/Mac)
├── dev.ps1                        # Development script (Windows)
├── dev.bat                        # Development script (Windows)
├── .gitignore                     # Git ignore patterns
└── README.md                      # This file
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- OpenAI API key

### 1. Environment Setup

Create and configure your `.env` file:

```bash
# Run the setup script (recommended)
python setup_env.py

# Or manually copy from template
cp env.example .env

# Edit .env and add your OpenAI API key
OPENAI_API_KEY=sk-your-actual-openai-api-key-here
```

**Required Configuration:**
- `OPENAI_API_KEY`: Your OpenAI API key (required)

**Optional Configuration:**
- `AGENT_MODEL`: OpenAI model to use (default: gpt-4)
- `AGENT_TEMPERATURE`: Response creativity (default: 0.3)
- `AGENT_MAX_TOKENS`: Maximum response length (default: 1000)
- `ENABLE_RAG`: Enable document processing (default: true)
- `ENABLE_CACHE`: Enable response caching (default: true)

### 2. Run with Docker Compose

```bash
# Development mode (with auto-reload)
docker-compose -f docker-compose.dev.yml up --build

# Production mode
docker-compose up --build
```

### 3. Access the Application

- **Frontend (Streamlit)**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database Admin (pgAdmin)**: http://localhost:5051

### 4. Upload Documents for Fine-Tuning

1. **Upload your IRS PDF (or any document)**:
   ```bash
   curl -X POST "http://localhost:8000/rag/upload-for-fine-tuning" \
     -F "file=@your_document.pdf" \
     -F "chunk_size=1000" \
     -F "overlap=200"
   ```

2. **Test the integration**:
   ```bash
   curl -X POST "http://localhost:8000/ai/query" \
     -H "Content-Type: application/json" \
     -d '{
       "query": "What are the tax filing deadlines for 2024?",
       "session_id": "test_session"
     }'
   ```

## 🔧 API Endpoints

### AI Query Endpoints

#### POST `/ai/query`
Submit a query to the AI assistant with conversation context.

**Request:**
```json
{
  "query": "What are the key tax changes for 2024?",
  "session_id": "user_session_123"
}
```

**Response:**
```json
{
  "answer": "Here are the key tax changes for 2024...",
  "model_used": "gpt-4",
  "latency": 2450,
  "success": true,
  "fine_tuning_metadata": {
    "response_type": "tax_planning",
    "parameters_used": {
      "temperature": 0.1,
      "max_tokens": 1200
    }
  }
}
```

#### GET `/ai/conversations/{session_id}`
Get conversation history for a session.

### RAG Document Endpoints

#### POST `/rag/upload-for-fine-tuning`
Upload and process documents with enhanced analytics.

**Request:**
```bash
curl -X POST "http://localhost:8000/rag/upload-for-fine-tuning" \
  -F "file=@document.pdf" \
  -F "chunk_size=1000" \
  -F "overlap=200" \
  -F "include_tokenization=true" \
  -F "quality_check=true"
```

**Response:**
```json
{
  "message": "Successfully processed document.pdf for fine-tuning",
  "documents_processed": 1,
  "chunks_created": 15,
  "fine_tuning_metadata": {
    "total_tokens": 4500,
    "avg_tokens_per_chunk": 300,
    "quality_metrics": {
      "quality_score": 0.85,
      "uniqueness_ratio": 0.92
    }
  }
}
```

#### GET `/rag/stats`
Get RAG system statistics.

#### GET `/rag/sources`
Get document source analysis.

## 🛠️ Development

### Running Locally (without Docker)

1. **Backend Setup:**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

2. **Frontend Setup:**
```bash
cd frontend
pip install -r requirements.txt
streamlit run app.py --server.port 8501
```

3. **Database Setup:**
```bash
# Start PostgreSQL (using Docker)
docker run -d \
  --name postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=accountant_ai \
  -p 5432:5432 \
  postgres:15

# Set DATABASE_URL environment variable
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/accountant_ai"
```

### Running Tests

```bash
# Run document fine-tuning tests
python tests/test_document_fine_tuning.py

# Run cache detection tests
python tests/test_cache_detection.py

# Run database tests
python tests/test_db.py
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@postgres:5432/accountant_ai` |
| `AGENT_MODEL` | OpenAI model to use | `gpt-4` |
| `AGENT_TEMPERATURE` | Response creativity (0.0-1.0) | `0.3` |
| `AGENT_MAX_TOKENS` | Maximum response length | `1000` |
| `ENABLE_RAG` | Enable RAG system | `true` |
| `ENABLE_CACHE` | Enable response caching | `true` |
| `AGENT_MAX_CONVERSATION_HISTORY` | Conversation context length | `6` |
| `AGENT_MAX_CONTEXT_LENGTH` | Maximum context tokens | `4000` |

**Security Note:** 
- Passwords and sensitive data are stored in the `.env` file and are never logged or exposed in the application output
- Database credentials should be provided via `DATABASE_URL` environment variable only
- Individual database variables (POSTGRES_USER, POSTGRES_PASSWORD, etc.) are not exposed in the application configuration

## 🔍 Fine-Tuning Features

### Parameter Optimization
- **Temperature**: Control response creativity (0.0 = deterministic, 1.0 = very creative)
- **Max Tokens**: Limit response length for cost efficiency
- **Top P**: Nucleus sampling for response diversity
- **Frequency/Presence Penalty**: Reduce repetition and encourage new topics

### Prompt Engineering
- **Dynamic Templates**: Select prompts based on query type
- **Context Enhancement**: Add time-sensitive and complexity-level context
- **Performance Optimization**: Optimize prompts for better responses

### A/B Testing
- **Experiment Management**: Create and track fine-tuning experiments
- **Performance Comparison**: Compare different parameter configurations
- **Statistical Analysis**: Confidence levels and winner determination

### Quality Metrics
- **Response Quality**: User satisfaction and accuracy tracking
- **Token Efficiency**: Monitor token usage and cost optimization
- **Retrieval Accuracy**: Document search relevance metrics

## 📊 Monitoring & Observability

- **Structured Logging**: Comprehensive logging with timestamps and levels
- **Performance Metrics**: Response time, model usage, and user activity
- **Health Checks**: Backend and database health monitoring
- **Error Handling**: Retry logic with exponential backoff
- **Analytics Dashboard**: Real-time metrics and performance insights
- **Fine-Tuning Analytics**: Experiment tracking and optimization insights

## 🚀 Deployment

### Production Considerations

1. **Security:**
   - Environment variables for sensitive data
   - Authentication and authorization
   - CORS configuration for production domains
   - Rate limiting and request validation

2. **Performance:**
   - Redis caching for responses
   - Database connection pooling
   - Vector database optimization
   - Load balancing for high traffic

3. **Monitoring:**
   - Sentry for error tracking
   - Structured logging with ELK stack
   - Health check endpoints
   - Performance metrics collection

4. **Scaling:**
   - Horizontal scaling with load balancers
   - Database read replicas
   - Vector database clustering
   - Microservices architecture

## 📚 Documentation

- **[Fine-Tuning Guide](docs/FINE_TUNING_GUIDE.md)**: Comprehensive guide to agent fine-tuning
- **[Document Processing Guide](docs/DOCUMENT_FINE_TUNING_GUIDE.md)**: How to use documents for fine-tuning
- **[Conversation Memory](docs/CONVERSATION_MEMORY.md)**: Conversation management system
- **[Development Guide](docs/DEVELOPMENT.md)**: Development setup and best practices

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests in the `tests/` directory
5. Update documentation
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

If you encounter any issues:

1. Check the logs: `docker-compose logs`
2. Verify environment variables are set correctly
3. Ensure OpenAI API key is valid
4. Check database connectivity
5. Review the documentation in the `docs/` folder

## 🎯 Roadmap

- [x] AI-powered assistant with GPT-4
- [x] Document processing and RAG system
- [x] Advanced fine-tuning capabilities
- [x] Conversation memory and context management
- [x] Comprehensive analytics dashboard
- [x] Multi-format document support
- [ ] User authentication and authorization
- [ ] Integration with accounting software APIs
- [ ] Multi-language support
- [ ] Mobile-responsive design
- [ ] Real-time notifications
- [ ] Advanced caching and performance optimization
- [ ] Custom model fine-tuning
- [ ] Ensemble methods for improved accuracy
