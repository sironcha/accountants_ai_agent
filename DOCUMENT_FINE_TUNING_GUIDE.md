# Document Fine-Tuning Guide

This guide explains how to use uploaded documents (like your IRS PDF) for embedding, tokenization, and fine-tuning your AI agent.

## Overview

Your system supports two approaches for document integration:

1. **Direct File Upload** - Simple upload for immediate RAG integration
2. **Fine-Tuning Upload** - Enhanced processing with analytics for optimization

## Quick Start: Using Your IRS PDF

### Option 1: Direct Upload (Simplest)

**Yes, direct file upload is sufficient for basic fine-tuning!**

1. **Upload your IRS PDF**:
   ```bash
   curl -X POST "http://localhost:8000/rag/upload" \
     -F "file=@irs_document.pdf" \
     -F "chunk_size=1000" \
     -F "overlap=200"
   ```

2. **What happens automatically**:
   - PDF text is extracted and cleaned
   - Text is chunked into 1000-character pieces with 200-character overlap
   - Each chunk is embedded using sentence transformers
   - Embeddings are stored in FAISS vector database
   - Agent automatically uses these chunks for context

3. **Test the integration**:
   ```bash
   curl -X POST "http://localhost:8000/ai/query" \
     -H "Content-Type: application/json" \
     -d '{
       "query": "What are the tax filing deadlines for 2024?",
       "session_id": "test_session"
     }'
   ```

### Option 2: Enhanced Fine-Tuning Upload

For better analytics and optimization:

```bash
curl -X POST "http://localhost:8000/rag/upload-for-fine-tuning" \
  -F "file=@irs_document.pdf" \
  -F "chunk_size=1000" \
  -F "overlap=200" \
  -F "include_tokenization=true" \
  -F "quality_check=true"
```

**Response includes**:
- Processing statistics
- Token counts for each chunk
- Quality assessment metrics
- Fine-tuning recommendations

## Document Processing Workflow

### 1. File Upload & Validation
- Supports: PDF, DOCX, TXT, MD files
- Automatic file type detection
- Size and format validation

### 2. Text Extraction
- **PDF**: Uses PyPDF2 for text extraction with page markers
- **DOCX**: Extracts text while preserving structure
- **TXT/MD**: Direct text processing
- **Cleaning**: Removes excessive whitespace, normalizes formatting

### 3. Text Chunking
- Configurable chunk size (default: 1000 characters)
- Overlap between chunks (default: 200 characters)
- Preserves semantic boundaries where possible

### 4. Tokenization (Fine-Tuning Mode)
- Uses GPT-4 tokenizer (cl100k_base)
- Counts tokens per chunk
- Tracks total token usage
- Helps optimize context length

### 5. Embedding Generation
- Uses sentence-transformers (all-MiniLM-L6-v2)
- Generates 384-dimensional embeddings
- Stores in FAISS vector database for fast retrieval

### 6. Quality Assessment
- Analyzes chunk length distribution
- Checks for duplicate content
- Calculates overall quality score
- Provides optimization recommendations

## Integration with Fine-Tuning System

### Automatic Context Retrieval

When you ask questions, the system:

1. **Searches relevant chunks** from your uploaded documents
2. **Retrieves top matches** based on semantic similarity
3. **Includes context** in the AI prompt
4. **Tracks usage analytics** for fine-tuning optimization

### Fine-Tuning Analytics

The system provides detailed analytics:

```json
{
  "query": "What are the tax filing deadlines?",
  "total_results": 3,
  "avg_similarity_score": 0.85,
  "source_distribution": {
    "irs_document.pdf": 2,
    "tax_guide.pdf": 1
  },
  "token_distribution": {
    "800-899": 1,
    "900-999": 2
  }
}
```

## Advanced Fine-Tuning Features

### 1. Document Source Tracking
- Track which documents contribute to responses
- Analyze source distribution patterns
- Optimize document selection

### 2. Token Usage Optimization
- Monitor token consumption per query
- Optimize chunk sizes for cost efficiency
- Balance context length vs. performance

### 3. Quality Metrics
- Chunk length analysis
- Content uniqueness scoring
- Processing quality assessment

### 4. Retrieval Analytics
- Similarity score tracking
- Source document analysis
- Performance optimization insights

## Best Practices

### Document Preparation
1. **Use high-quality PDFs** with clear text (not scanned images)
2. **Organize content logically** for better chunking
3. **Include relevant metadata** in filenames
4. **Consider document size** - larger documents create more chunks

### Chunking Strategy
1. **Start with 1000-character chunks** with 200-character overlap
2. **Adjust based on content type**:
   - Technical documents: 800-1200 characters
   - General text: 1000-1500 characters
   - Structured data: 500-800 characters
3. **Monitor quality metrics** and adjust accordingly

### Token Optimization
1. **Track token usage** per document and query
2. **Balance context length** with response quality
3. **Consider cost implications** for large documents
4. **Use token counts** to optimize chunk sizes

### Quality Monitoring
1. **Review quality scores** after processing
2. **Check for duplicate content** in chunks
3. **Monitor similarity scores** in searches
4. **Adjust parameters** based on performance

## Example Workflows

### Workflow 1: IRS Tax Guide Integration

```bash
# 1. Upload IRS document
curl -X POST "http://localhost:8000/rag/upload-for-fine-tuning" \
  -F "file=@irs_tax_guide_2024.pdf" \
  -F "chunk_size=1200" \
  -F "overlap=300"

# 2. Check processing results
curl "http://localhost:8000/rag/stats"

# 3. Test with tax-related queries
curl -X POST "http://localhost:8000/ai/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the new tax deductions for 2024?",
    "session_id": "tax_session"
  }'
```

### Workflow 2: Multiple Document Integration

```bash
# Upload multiple documents
curl -X POST "http://localhost:8000/rag/upload-for-fine-tuning" \
  -F "file=@accounting_standards.pdf"

curl -X POST "http://localhost:8000/rag/upload-for-fine-tuning" \
  -F "file=@business_tax_guide.pdf"

curl -X POST "http://localhost:8000/rag/upload-for-fine-tuning" \
  -F "file=@compliance_checklist.pdf"

# Get document sources analysis
curl "http://localhost:8000/rag/sources"
```

## Monitoring and Optimization

### Performance Metrics
- **Response quality**: User satisfaction scores
- **Retrieval accuracy**: Similarity score distribution
- **Token efficiency**: Tokens used per response
- **Source diversity**: Document source distribution

### Optimization Strategies
1. **Adjust chunk sizes** based on content type
2. **Fine-tune similarity thresholds** for better retrieval
3. **Optimize overlap** for context continuity
4. **Monitor and adjust** based on usage patterns

## Troubleshooting

### Common Issues

1. **Low similarity scores**:
   - Increase chunk size
   - Adjust overlap
   - Check document quality

2. **High token usage**:
   - Reduce chunk size
   - Optimize chunking strategy
   - Use more selective retrieval

3. **Poor response quality**:
   - Check document relevance
   - Adjust similarity threshold
   - Review chunk quality

### Debug Commands

```bash
# Check document processing quality
curl "http://localhost:8000/rag/stats"

# Analyze document sources
curl "http://localhost:8000/rag/sources"

# Test retrieval with specific query
curl -X POST "http://localhost:8000/rag/search" \
  -H "Content-Type: application/json" \
  -d '{"query": "test query", "top_k": 5}'
```

## Conclusion

**Direct file upload is sufficient** for most fine-tuning needs. The system automatically:

- Processes and embeds your documents
- Integrates them into the RAG system
- Provides context for AI responses
- Tracks usage for optimization

For advanced users, the fine-tuning upload provides additional analytics and optimization capabilities.

Start with direct upload, then use the enhanced features as needed for optimization! 