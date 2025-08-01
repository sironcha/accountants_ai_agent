from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session
from typing import List, Optional
import logging
import os
import shutil
from pathlib import Path

from database import get_db
from services.rag import RAGService
from services.document_processor import DocumentProcessor

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
rag_service = RAGService()
document_processor = DocumentProcessor()

# Create upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

class DocumentUploadResponse(BaseModel):
    message: str
    documents_processed: int
    chunks_created: int

class SearchResponse(BaseModel):
    query: str
    results: List[dict]
    total_results: int

class DocumentInfo(BaseModel):
    file_name: str
    file_type: str
    chunk_count: int
    upload_date: str

@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    chunk_size: int = Form(1000),
    overlap: int = Form(200),
    db: Session = Depends(get_db)
):
    """
    Upload and process a document for RAG.
    """
    try:
        # Validate file type
        file_extension = Path(file.filename).suffix.lower()
        if file_extension not in document_processor.get_supported_extensions():
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type. Supported: {document_processor.get_supported_extensions()}"
            )
        
        # Save uploaded file
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process document
        documents = document_processor.process_file(
            str(file_path), 
            chunk_size=chunk_size, 
            overlap=overlap
        )
        
        # Add to vector database
        rag_service.add_documents(documents)
        
        # Clean up uploaded file
        file_path.unlink()
        
        logger.info(f"Successfully processed {file.filename} into {len(documents)} chunks")
        
        return DocumentUploadResponse(
            message=f"Successfully processed {file.filename}",
            documents_processed=1,
            chunks_created=len(documents)
        )
        
    except Exception as e:
        logger.error(f"Error processing document {file.filename}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload-for-fine-tuning")
async def upload_document_for_fine_tuning(
    file: UploadFile = File(...),
    chunk_size: int = Form(1000),
    overlap: int = Form(200),
    include_tokenization: bool = Form(True),
    quality_check: bool = Form(True),
    db: Session = Depends(get_db)
):
    """
    Upload and process a document specifically for fine-tuning with enhanced analytics.
    """
    try:
        # Validate file type
        file_extension = Path(file.filename).suffix.lower()
        if file_extension not in document_processor.get_supported_extensions():
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type. Supported: {document_processor.get_supported_extensions()}"
            )
        
        # Save uploaded file
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process document for fine-tuning
        result = document_processor.process_file_for_fine_tuning(
            str(file_path), 
            chunk_size=chunk_size, 
            overlap=overlap,
            include_tokenization=include_tokenization,
            quality_check=quality_check
        )
        
        # Add to vector database
        rag_service.add_documents(result['documents'])
        
        # Clean up uploaded file
        file_path.unlink()
        
        logger.info(f"Successfully processed {file.filename} for fine-tuning")
        
        return {
            "message": f"Successfully processed {file.filename} for fine-tuning",
            "documents_processed": 1,
            "chunks_created": len(result['documents']),
            "fine_tuning_metadata": result['fine_tuning_metadata']
        }
        
    except Exception as e:
        logger.error(f"Error processing document {file.filename} for fine-tuning: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload-directory")
async def upload_directory(
    directory_path: str = Form(...),
    chunk_size: int = Form(1000),
    overlap: int = Form(200),
    db: Session = Depends(get_db)
):
    """
    Process all documents in a directory for RAG.
    """
    try:
        if not os.path.exists(directory_path):
            raise HTTPException(status_code=400, detail="Directory not found")
        
        # Process directory
        documents = document_processor.process_directory(
            directory_path, 
            chunk_size=chunk_size, 
            overlap=overlap
        )
        
        # Add to vector database
        rag_service.add_documents(documents)
        
        logger.info(f"Successfully processed directory {directory_path} into {len(documents)} chunks")
        
        return {
            "message": f"Successfully processed directory {directory_path}",
            "documents_processed": len(set(doc["metadata"]["file_name"] for doc in documents)),
            "chunks_created": len(documents)
        }
        
    except Exception as e:
        logger.error(f"Error processing directory {directory_path}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search", response_model=SearchResponse)
async def search_documents(
    query: str = Form(...),
    top_k: int = Form(5),
    similarity_threshold: float = Form(0.5),
    db: Session = Depends(get_db)
):
    """
    Search for relevant documents using semantic similarity.
    """
    try:
        results = rag_service.search(query, top_k, similarity_threshold)
        return SearchResponse(query=query, results=results)
    except Exception as e:
        logger.error(f"Error searching documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_rag_stats(db: Session = Depends(get_db)):
    """
    Get statistics about the RAG system.
    """
    try:
        stats = rag_service.get_stats()
        return stats
    except Exception as e:
        logger.error(f"Error getting RAG stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sources")
async def get_document_sources(db: Session = Depends(get_db)):
    """
    Get information about document sources for fine-tuning analysis.
    """
    try:
        sources = rag_service.get_document_sources()
        return {"sources": sources}
    except Exception as e:
        logger.error(f"Error getting document sources: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/documents")
async def delete_documents(
    file_name: Optional[str] = None,
    file_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Delete documents from the vector database.
    """
    try:
        filter_criteria = {}
        if file_name:
            filter_criteria["file_name"] = file_name
        if file_type:
            filter_criteria["file_type"] = file_type
        
        rag_service.delete_documents(filter_criteria)
        
        return {"message": f"Deleted documents matching criteria: {filter_criteria}"}
        
    except Exception as e:
        logger.error(f"Error deleting documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/supported-formats")
async def get_supported_formats():
    """
    Get list of supported document formats.
    """
    return {
        "supported_extensions": document_processor.get_supported_extensions(),
        "description": "Supported file formats for document upload and processing"
    } 