import os
import pickle
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import json
from agent_config import AgentConfig

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2", index_path: str = "vector_index"):
        """
        Initialize RAG service with FAISS vector database.
        
        Args:
            model_name: Sentence transformer model name
            index_path: Path to store FAISS index and metadata
        """
        self.model_name = model_name
        self.index_path = Path(index_path)
        self.index_path.mkdir(exist_ok=True)
        
        # Initialize sentence transformer
        logger.info(f"Loading sentence transformer model: {model_name}")
        self.embedder = SentenceTransformer(model_name)
        
        # Initialize FAISS index
        self.index = None
        self.documents = []
        self.metadata = []
        
        # Load existing index if available
        self._load_index()
    
    def _load_index(self):
        """Load existing FAISS index and metadata if available."""
        index_file = self.index_path / "faiss_index.bin"
        metadata_file = self.index_path / "metadata.json"
        
        if index_file.exists() and metadata_file.exists():
            try:
                # Load FAISS index
                self.index = faiss.read_index(str(index_file))
                
                # Load metadata
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.documents = data.get('documents', [])
                    self.metadata = data.get('metadata', [])
                
                logger.info(f"Loaded existing index with {len(self.documents)} documents")
            except Exception as e:
                logger.error(f"Error loading existing index: {e}")
                self._create_new_index()
        else:
            self._create_new_index()
    
    def _create_new_index(self):
        """Create a new FAISS index."""
        dimension = self.embedder.get_sentence_embedding_dimension()
        self.index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        logger.info(f"Created new FAISS index with dimension {dimension}")
    
    def _save_index(self):
        """Save FAISS index and metadata to disk."""
        try:
            # Save FAISS index
            index_file = self.index_path / "faiss_index.bin"
            faiss.write_index(self.index, str(index_file))
            
            # Save metadata
            metadata_file = self.index_path / "metadata.json"
            data = {
                'documents': self.documents,
                'metadata': self.metadata
            }
            with open(metadata_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Saved index with {len(self.documents)} documents")
        except Exception as e:
            logger.error(f"Error saving index: {e}")
    
    def add_documents(self, documents: List[Dict[str, Any]]):
        """
        Add documents to the vector database.
        
        Args:
            documents: List of documents with 'text' and optional 'metadata' keys
        """
        if not documents:
            return
        
        # Extract texts and metadata
        texts = []
        new_metadata = []
        
        for doc in documents:
            text = doc.get('text', '').strip()
            if text:
                texts.append(text)
                new_metadata.append(doc.get('metadata', {}))
        
        if not texts:
            return
        
        # Generate embeddings
        logger.info(f"Generating embeddings for {len(texts)} documents")
        embeddings = self.embedder.encode(texts, show_progress_bar=True)
        
        # Add to FAISS index
        self.index.add(embeddings.astype('float32'))
        
        # Update documents and metadata
        self.documents.extend(texts)
        self.metadata.extend(new_metadata)
        
        # Save updated index
        self._save_index()
        
        logger.info(f"Added {len(texts)} documents to vector database")
    
    def search(self, query: str, top_k: int = 5, similarity_threshold: float = None) -> List[Dict[str, Any]]:
        """
        Search for relevant documents using semantic similarity.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            similarity_threshold: Minimum similarity score threshold (uses config default if None)
            
        Returns:
            List of relevant documents with similarity scores
        """
        if not self.documents or self.index is None:
            return []
        
        # Use config default if similarity_threshold not provided
        if similarity_threshold is None:
            similarity_threshold = AgentConfig.AGENT_SIMILARITY_THRESHOLD
        
        # Generate query embedding
        query_embedding = self.embedder.encode([query])
        
        # Search in FAISS index
        scores, indices = self.index.search(query_embedding.astype('float32'), top_k)
        
        # Filter results by similarity threshold
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.documents) and score >= similarity_threshold:
                results.append({
                    'text': self.documents[idx],
                    'metadata': self.metadata[idx] if idx < len(self.metadata) else {},
                    'similarity_score': float(score)
                })
        
        logger.info(f"Found {len(results)} relevant documents for query: {query[:50]}...")
        return results
    
    def get_context_for_query(self, query: str, max_context_length: int = None) -> str:
        """
        Get relevant context for a query to augment AI responses.
        
        Args:
            query: User query
            max_context_length: Maximum length of context to include (uses config default if None)
            
        Returns:
            Formatted context string
        """
        # Use config default if max_context_length not provided
        if max_context_length is None:
            max_context_length = AgentConfig.AGENT_MAX_CONTEXT_LENGTH
        
        relevant_docs = self.search(query, top_k=3, similarity_threshold=AgentConfig.AGENT_SIMILARITY_THRESHOLD)
        
        if not relevant_docs:
            return ""
        
        # Format context
        context_parts = []
        current_length = 0
        
        for doc in relevant_docs:
            doc_text = doc['text']
            if current_length + len(doc_text) > max_context_length:
                break
            
            context_parts.append(f"Document: {doc_text}")
            current_length += len(doc_text)
        
        context = "\n\n".join(context_parts)
        return context
    
    def delete_documents(self, filter_criteria: Dict[str, Any] = None):
        """
        Delete documents from the vector database.
        Note: FAISS doesn't support direct deletion, so we rebuild the index.
        
        Args:
            filter_criteria: Criteria to filter documents for deletion
        """
        if not filter_criteria:
            # Delete all documents
            self.documents = []
            self.metadata = []
            self._create_new_index()
            self._save_index()
            logger.info("Deleted all documents from vector database")
            return
        
        # Filter documents to keep
        documents_to_keep = []
        metadata_to_keep = []
        
        for doc, meta in zip(self.documents, self.metadata):
            should_delete = True
            for key, value in filter_criteria.items():
                if meta.get(key) != value:
                    should_delete = False
                    break
            
            if not should_delete:
                documents_to_keep.append(doc)
                metadata_to_keep.append(meta)
        
        # Rebuild index with remaining documents
        if documents_to_keep:
            embeddings = self.embedder.encode(documents_to_keep)
            self._create_new_index()
            self.index.add(embeddings.astype('float32'))
            self.documents = documents_to_keep
            self.metadata = metadata_to_keep
        else:
            self.documents = []
            self.metadata = []
            self._create_new_index()
        
        self._save_index()
        logger.info(f"Deleted documents matching criteria: {filter_criteria}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the vector database."""
        return {
            'total_documents': len(self.documents),
            'index_size': self.index.ntotal if self.index else 0,
            'embedding_dimension': self.embedder.get_sentence_embedding_dimension(),
            'model_name': self.model_name
        }
    
    def get_document_sources(self) -> List[Dict[str, Any]]:
        """Get information about document sources for fine-tuning analysis."""
        if not self.metadata:
            return []
        
        # Group documents by source file
        sources = {}
        for i, meta in enumerate(self.metadata):
            file_name = meta.get('file_name', 'unknown')
            if file_name not in sources:
                sources[file_name] = {
                    'file_name': file_name,
                    'file_type': meta.get('file_type', 'unknown'),
                    'chunk_count': 0,
                    'total_tokens': 0,
                    'upload_date': meta.get('upload_date', 'unknown')
                }
            
            sources[file_name]['chunk_count'] += 1
            sources[file_name]['total_tokens'] += meta.get('token_count', 0)
        
        return list(sources.values())
    
    def search_for_fine_tuning(
        self, 
        query: str, 
        top_k: int = 5, 
        similarity_threshold: float = 0.5,
        include_source_analysis: bool = True
    ) -> Dict[str, Any]:
        """
        Enhanced search specifically for fine-tuning with detailed analytics.
        
        Args:
            query: Search query
            top_k: Number of top results to return
            similarity_threshold: Minimum similarity score threshold
            include_source_analysis: Whether to include source document analysis
            
        Returns:
            Dictionary with search results and fine-tuning analytics
        """
        # Perform regular search
        results = self.search(query, top_k, similarity_threshold)
        
        # Prepare fine-tuning analytics
        analytics = {
            'query': query,
            'total_results': len(results),
            'avg_similarity_score': 0,
            'source_distribution': {},
            'token_distribution': {}
        }
        
        if results:
            # Calculate average similarity score
            scores = [r['similarity_score'] for r in results]
            analytics['avg_similarity_score'] = sum(scores) / len(scores)
            
            # Analyze source distribution
            for result in results:
                file_name = result['metadata'].get('file_name', 'unknown')
                analytics['source_distribution'][file_name] = analytics['source_distribution'].get(file_name, 0) + 1
                
                # Token distribution
                token_count = result['metadata'].get('token_count', 0)
                if token_count > 0:
                    token_range = f"{(token_count // 100) * 100}-{(token_count // 100) * 100 + 99}"
                    analytics['token_distribution'][token_range] = analytics['token_distribution'].get(token_range, 0) + 1
        
        return {
            'results': results,
            'analytics': analytics
        }
    
    def get_context_for_fine_tuning(
        self, 
        query: str, 
        max_context_length: int = 3000,
        include_metadata: bool = True
    ) -> Dict[str, Any]:
        """
        Get enhanced context for fine-tuning with detailed metadata.
        
        Args:
            query: User query
            max_context_length: Maximum length of context to include
            include_metadata: Whether to include detailed metadata
            
        Returns:
            Dictionary with context and fine-tuning information
        """
        search_result = self.search_for_fine_tuning(query, top_k=3, similarity_threshold=0.3)
        relevant_docs = search_result['results']
        
        if not relevant_docs:
            return {
                'context': "",
                'sources_used': [],
                'total_tokens': 0,
                'quality_metrics': {}
            }
        
        # Build context
        context_parts = []
        sources_used = []
        total_tokens = 0
        current_length = 0
        
        for doc in relevant_docs:
            doc_text = doc['text']
            if current_length + len(doc_text) > max_context_length:
                break
            
            if include_metadata:
                source_info = f"[Source: {doc['metadata'].get('file_name', 'unknown')}, Chunk: {doc['metadata'].get('chunk_index', 'unknown')}]"
                context_parts.append(f"{source_info}\n{doc_text}")
            else:
                context_parts.append(doc_text)
            
            sources_used.append(doc['metadata'].get('file_name', 'unknown'))
            total_tokens += doc['metadata'].get('token_count', 0)
            current_length += len(doc_text)
        
        context = "\n\n".join(context_parts)
        
        # Calculate quality metrics
        quality_metrics = {
            'context_length': len(context),
            'sources_count': len(set(sources_used)),
            'total_tokens': total_tokens,
            'avg_similarity': search_result['analytics']['avg_similarity_score']
        }
        
        return {
            'context': context,
            'sources_used': list(set(sources_used)),
            'total_tokens': total_tokens,
            'quality_metrics': quality_metrics,
            'search_analytics': search_result['analytics']
        } 