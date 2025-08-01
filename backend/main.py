from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base
from routes.ai import router as ai_router
from routes.rag import router as rag_router
import logging

from dotenv import load_dotenv
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Accountants AI Agent API",
    description="AI-powered assistant for accountants and finance professionals",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://frontend:8501"],  # Streamlit frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ai_router, prefix="/api/v1", tags=["ai"])
app.include_router(rag_router, prefix="/api/v1/rag", tags=["rag"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def root():
    return {
        "message": "Accountants AI Agent Backend is running 🚀",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
def health():
    return {"status": "healthy", "service": "main-api"}

@app.on_event("startup")
async def startup_event():
    logger.info("Starting Accountants AI Agent Backend...")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down Accountants AI Agent Backend...")
