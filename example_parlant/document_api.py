"""
Document Upload REST API
Provides HTTP endpoints for uploading and managing hospital documents
"""

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import uvicorn
import shutil
from typing import Optional
from document_tool import get_rag_instance, upload_document, get_document_stats

# Initialize FastAPI app
app = FastAPI(
    title="Hospital Document Management API",
    description="API for uploading and managing hospital documents for RAG chatbot",
    version="1.0.0"
)

# Add CORS middleware to allow web interface access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Upload directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "Hospital Document Management API",
        "version": "1.0.0",
        "endpoints": {
            "upload": "/upload-document",
            "stats": "/document-stats",
            "documents": "/list-documents",
            "search": "/search",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "document-api"}


@app.post("/upload-document")
async def upload_document_api(
    file: UploadFile = File(...),
    document_name: Optional[str] = Form(None)
):
    """
    Upload a PDF document to the RAG system
    
    Parameters:
    - file: PDF file to upload
    - document_name: Optional name for the document (uses filename if not provided)
    
    Returns:
    - Success message with number of chunks created
    """
    
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(
            status_code=400, 
            detail="Only PDF files are supported"
        )
    
    # Use provided name or filename
    doc_name = document_name if document_name else Path(file.filename).stem
    
    try:
        # Save uploaded file temporarily
        temp_file_path = UPLOAD_DIR / file.filename
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Process and add to RAG system
        rag = get_rag_instance()
        chunks_added = rag.add_document(
            str(temp_file_path), 
            doc_name
        )
        
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "message": f"Document '{doc_name}' uploaded successfully",
                "filename": file.filename,
                "document_name": doc_name,
                "chunks_added": chunks_added
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing document: {str(e)}"
        )
    finally:
        # Clean up temporary file
        if temp_file_path.exists():
            temp_file_path.unlink()


@app.get("/document-stats")
async def get_stats():
    """
    Get statistics about the document database
    
    Returns:
    - Total documents
    - Total chunks
    - Embedding dimension
    """
    try:
        rag = get_rag_instance()
        stats = rag.get_stats()
        
        # Get unique document names
        document_names = list(set(
            chunk['document_name'] 
            for chunk in rag.document_chunks
        ))
        
        return {
            "status": "success",
            "stats": {
                "total_documents": stats['total_documents'],
                "total_chunks": stats['total_chunks'],
                "embedding_dimension": stats['embedding_dimension'],
                "document_names": document_names
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving stats: {str(e)}"
        )


@app.get("/list-documents")
async def list_documents():
    """
    List all uploaded documents with their chunk counts
    
    Returns:
    - List of documents with metadata
    """
    try:
        rag = get_rag_instance()
        
        if not rag.document_chunks:
            return {
                "status": "success",
                "documents": [],
                "message": "No documents uploaded yet"
            }
        
        # Group chunks by document
        doc_groups = {}
        for chunk in rag.document_chunks:
            doc_name = chunk['document_name']
            if doc_name not in doc_groups:
                doc_groups[doc_name] = []
            doc_groups[doc_name].append(chunk)
        
        # Create document list
        documents = []
        for doc_name, chunks in doc_groups.items():
            documents.append({
                "document_name": doc_name,
                "chunk_count": len(chunks),
                "sample_text": chunks[0]['text'][:200] + "..." if chunks else ""
            })
        
        return {
            "status": "success",
            "total_documents": len(documents),
            "documents": documents
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing documents: {str(e)}"
        )


@app.post("/search")
async def search_documents(query: str = Form(...), top_k: int = Form(3)):
    """
    Search documents for relevant information
    
    Parameters:
    - query: Search query
    - top_k: Number of results to return (default: 3)
    
    Returns:
    - Relevant document chunks
    """
    try:
        rag = get_rag_instance()
        
        if rag.index.ntotal == 0:
            return {
                "status": "success",
                "results": [],
                "message": "No documents available for search"
            }
        
        results = rag.search(query, top_k=top_k)
        
        return {
            "status": "success",
            "query": query,
            "results_count": len(results),
            "results": [
                {
                    "document_name": r['document_name'],
                    "text": r['text'],
                    "relevance_score": r['relevance_score'],
                    "distance": r['distance']
                }
                for r in results
            ]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error searching documents: {str(e)}"
        )


@app.delete("/clear-database")
async def clear_database():
    """
    Clear all documents from the database (USE WITH CAUTION!)
    
    Returns:
    - Success message
    """
    try:
        import os
        
        # Delete FAISS index and chunks
        vector_db_path = Path("parlant-data/vector_store")
        index_file = vector_db_path / "faiss.index"
        chunks_file = vector_db_path / "chunks.pkl"
        
        if index_file.exists():
            index_file.unlink()
        if chunks_file.exists():
            chunks_file.unlink()
        
        return {
            "status": "success",
            "message": "All documents cleared from database"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error clearing database: {str(e)}"
        )


if __name__ == "__main__":
    print("=" * 70)
    print("🚀 Starting Hospital Document Management API")
    print("=" * 70)
    print()
    print("📡 API will be available at: http://localhost:8000")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Interactive API: http://localhost:8000/redoc")
    print()
    print("Available endpoints:")
    print("  POST /upload-document    - Upload a PDF document")
    print("  GET  /document-stats     - Get database statistics")
    print("  GET  /list-documents     - List all documents")
    print("  POST /search             - Search documents")
    print("  GET  /health             - Health check")
    print()
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
