import os
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import PyPDF2
from docx import Document
import re
import tiktoken
from datetime import datetime

logger = logging.getLogger(__name__)

class DocumentProcessor:
    """Process various document types and extract text for vector database."""
    
    def __init__(self):
        self.supported_extensions = {'.pdf', '.docx', '.txt', '.md'}
        # Initialize tokenizer for token counting
        try:
            self.tokenizer = tiktoken.get_encoding("cl100k_base")  # GPT-4 tokenizer
        except:
            self.tokenizer = None
            logger.warning("tiktoken not available, token counting disabled")
    
    def process_file(self, file_path: str, chunk_size: int = 1000, overlap: int = 200) -> List[Dict[str, Any]]:
        """
        Process a single file and return chunks of text with metadata.
        
        Args:
            file_path: Path to the file
            chunk_size: Size of text chunks
            overlap: Overlap between chunks
            
        Returns:
            List of document chunks with metadata
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if file_path.suffix.lower() not in self.supported_extensions:
            raise ValueError(f"Unsupported file type: {file_path.suffix}")
        
        # Extract text based on file type
        if file_path.suffix.lower() == '.pdf':
            text = self._extract_pdf_text(file_path)
        elif file_path.suffix.lower() == '.docx':
            text = self._extract_docx_text(file_path)
        else:
            text = self._extract_text_file(file_path)
        
        # Chunk the text
        chunks = self._chunk_text(text, chunk_size, overlap)
        
        # Add metadata
        documents = []
        for i, chunk in enumerate(chunks):
            documents.append({
                'text': chunk,
                'metadata': {
                    'file_name': file_path.name,
                    'file_path': str(file_path),
                    'file_type': file_path.suffix.lower(),
                    'chunk_index': i,
                    'total_chunks': len(chunks),
                    'chunk_size': len(chunk)
                }
            })
        
        logger.info(f"Processed {file_path.name} into {len(documents)} chunks")
        return documents
    
    def process_file_for_fine_tuning(
        self, 
        file_path: str, 
        chunk_size: int = 1000, 
        overlap: int = 200,
        include_tokenization: bool = True,
        quality_check: bool = True
    ) -> Dict[str, Any]:
        """
        Process a file specifically for fine-tuning with enhanced metadata and quality checks.
        
        Args:
            file_path: Path to the file
            chunk_size: Size of text chunks
            overlap: Overlap between chunks
            include_tokenization: Whether to include token counts
            quality_check: Whether to perform quality assessment
            
        Returns:
            Dictionary with processed documents and fine-tuning metadata
        """
        # Process file normally first
        documents = self.process_file(file_path, chunk_size, overlap)
        
        # Add fine-tuning specific metadata
        fine_tuning_metadata = {
            'file_path': file_path,
            'file_name': Path(file_path).name,
            'total_chunks': len(documents),
            'processing_timestamp': str(datetime.now()),
            'chunk_size': chunk_size,
            'overlap': overlap
        }
        
        # Add tokenization data if requested
        if include_tokenization and self.tokenizer:
            total_tokens = 0
            for doc in documents:
                tokens = len(self.tokenizer.encode(doc['text']))
                doc['metadata']['token_count'] = tokens
                total_tokens += tokens
            
            fine_tuning_metadata['total_tokens'] = total_tokens
            fine_tuning_metadata['avg_tokens_per_chunk'] = total_tokens / len(documents) if documents else 0
        
        # Perform quality assessment if requested
        if quality_check:
            quality_metrics = self._assess_document_quality(documents)
            fine_tuning_metadata['quality_metrics'] = quality_metrics
        
        return {
            'documents': documents,
            'fine_tuning_metadata': fine_tuning_metadata
        }
    
    def _assess_document_quality(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Assess the quality of processed documents for fine-tuning."""
        if not documents:
            return {}
        
        total_chunks = len(documents)
        total_text_length = sum(len(doc['text']) for doc in documents)
        
        # Calculate quality metrics
        avg_chunk_length = total_text_length / total_chunks
        min_chunk_length = min(len(doc['text']) for doc in documents)
        max_chunk_length = max(len(doc['text']) for doc in documents)
        
        # Check for empty or very short chunks
        short_chunks = sum(1 for doc in documents if len(doc['text'].strip()) < 50)
        
        # Check for repetitive content
        unique_chunks = len(set(doc['text'].strip() for doc in documents))
        uniqueness_ratio = unique_chunks / total_chunks if total_chunks > 0 else 0
        
        return {
            'total_chunks': total_chunks,
            'avg_chunk_length': avg_chunk_length,
            'min_chunk_length': min_chunk_length,
            'max_chunk_length': max_chunk_length,
            'short_chunks_count': short_chunks,
            'uniqueness_ratio': uniqueness_ratio,
            'quality_score': self._calculate_quality_score(
                avg_chunk_length, short_chunks, uniqueness_ratio, total_chunks
            )
        }
    
    def _calculate_quality_score(
        self, 
        avg_length: float, 
        short_chunks: int, 
        uniqueness: float, 
        total_chunks: int
    ) -> float:
        """Calculate a quality score for the document processing."""
        # Length score (prefer chunks between 200-2000 characters)
        if avg_length < 200:
            length_score = avg_length / 200
        elif avg_length > 2000:
            length_score = 2000 / avg_length
        else:
            length_score = 1.0
        
        # Short chunks penalty
        short_chunk_penalty = 1.0 - (short_chunks / total_chunks) if total_chunks > 0 else 1.0
        
        # Uniqueness score
        uniqueness_score = uniqueness
        
        # Overall quality score (0-1)
        quality_score = (length_score * 0.4 + short_chunk_penalty * 0.3 + uniqueness_score * 0.3)
        
        return min(1.0, max(0.0, quality_score))
    
    def _extract_pdf_text(self, file_path: Path) -> str:
        """Extract text from PDF file."""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text.strip():
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
                
                return self._clean_text(text)
        except Exception as e:
            logger.error(f"Error extracting text from PDF {file_path}: {e}")
            raise
    
    def _extract_docx_text(self, file_path: Path) -> str:
        """Extract text from DOCX file."""
        try:
            doc = Document(file_path)
            text = ""
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
            
            return self._clean_text(text)
        except Exception as e:
            logger.error(f"Error extracting text from DOCX {file_path}: {e}")
            raise
    
    def _extract_text_file(self, file_path: Path) -> str:
        """Extract text from plain text file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                text = file.read()
                return self._clean_text(text)
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    text = file.read()
                    return self._clean_text(text)
            except Exception as e:
                logger.error(f"Error extracting text from file {file_path}: {e}")
                raise
        except Exception as e:
            logger.error(f"Error extracting text from file {file_path}: {e}")
            raise
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}]', '', text)
        
        # Normalize line breaks
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        return text.strip()
    
    def _chunk_text(self, text: str, chunk_size: int, overlap: int) -> List[str]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Input text
            chunk_size: Size of each chunk
            overlap: Overlap between chunks
            
        Returns:
            List of text chunks
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings
                sentence_endings = ['.', '!', '?', '\n\n']
                for ending in sentence_endings:
                    last_ending = text.rfind(ending, start, end)
                    if last_ending > start + chunk_size // 2:  # Only break if it's not too early
                        end = last_ending + 1
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position with overlap
            start = end - overlap
            if start >= len(text):
                break
        
        return chunks
    
    def process_directory(self, directory_path: str, chunk_size: int = 1000, overlap: int = 200) -> List[Dict[str, Any]]:
        """
        Process all supported files in a directory.
        
        Args:
            directory_path: Path to directory
            chunk_size: Size of text chunks
            overlap: Overlap between chunks
            
        Returns:
            List of all document chunks
        """
        directory_path = Path(directory_path)
        
        if not directory_path.exists() or not directory_path.is_dir():
            raise ValueError(f"Directory not found: {directory_path}")
        
        all_documents = []
        
        for file_path in directory_path.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                try:
                    documents = self.process_file(str(file_path), chunk_size, overlap)
                    all_documents.extend(documents)
                except Exception as e:
                    logger.error(f"Error processing file {file_path}: {e}")
                    continue
        
        logger.info(f"Processed {len(all_documents)} total chunks from directory {directory_path}")
        return all_documents
    
    def get_supported_extensions(self) -> List[str]:
        """Get list of supported file extensions."""
        return list(self.supported_extensions) 