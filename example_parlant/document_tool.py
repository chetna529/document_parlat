# document_tool.py
# RAG (Retrieval Augmented Generation) module for hospital document search

import os
import pickle
from pathlib import Path
from typing import List, Dict, Optional
import parlant.sdk as p

# PDF and text processing
try:
    from pypdf import PdfReader
except ImportError:
    print("Please install: pip install pypdf")
    
# Embeddings
try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    print("Please install: pip install sentence-transformers")

# Vector database
try:
    import faiss
    import numpy as np
except ImportError:
    print("Please install: pip install faiss-cpu")


class DocumentRAG:
    """
    Handles document upload, processing, embedding, and retrieval
    for hospital documents using FAISS vector database
    """
    
    def __init__(
        self, 
        vector_db_path: str = "parlant-data/vector_store",
        embedding_model: str = "all-MiniLM-L6-v2"
    ):
        """
        Initialize the RAG system
        
        Args:
            vector_db_path: Path to store FAISS index and document chunks
            embedding_model: Sentence transformer model name
        """
        self.vector_db_path = Path(vector_db_path)
        self.vector_db_path.mkdir(parents=True, exist_ok=True)
        
        self.index_file = self.vector_db_path / "faiss.index"
        self.chunks_file = self.vector_db_path / "chunks.pkl"
        
        # Load embedding model
        print(f"Loading embedding model: {embedding_model}")
        self.embedding_model = SentenceTransformer(embedding_model)
        self.embedding_dim = self.embedding_model.get_sentence_embedding_dimension()
        
        # Initialize or load FAISS index
        self.index = self._load_or_create_index()
        self.document_chunks = self._load_chunks()
        
    def _load_or_create_index(self) -> faiss.Index:
        """Load existing FAISS index or create new one"""
        if self.index_file.exists():
            print(f"Loading existing FAISS index from {self.index_file}")
            return faiss.read_index(str(self.index_file))
        else:
            print("Creating new FAISS index")
            # Using L2 distance for similarity
            return faiss.IndexFlatL2(self.embedding_dim)
    
    def _load_chunks(self) -> List[Dict]:
        """Load existing document chunks"""
        if self.chunks_file.exists():
            with open(self.chunks_file, 'rb') as f:
                return pickle.load(f)
        return []
    
    def _save_index(self):
        """Save FAISS index to disk"""
        faiss.write_index(self.index, str(self.index_file))
        print(f"FAISS index saved to {self.index_file}")
    
    def _save_chunks(self):
        """Save document chunks to disk"""
        with open(self.chunks_file, 'wb') as f:
            pickle.dump(self.document_chunks, f)
        print(f"Document chunks saved to {self.chunks_file}")
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from PDF file
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text from PDF
        """
        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
    
    def chunk_text(
        self, 
        text: str, 
        chunk_size: int = 500, 
        overlap: int = 50
    ) -> List[str]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Text to split
            chunk_size: Number of characters per chunk
            overlap: Number of characters to overlap between chunks
            
        Returns:
            List of text chunks
        """
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            end = start + chunk_size
            chunk = text[start:end]
            
            # Clean up chunk
            chunk = chunk.strip()
            if chunk:
                chunks.append(chunk)
            
            start += (chunk_size - overlap)
        
        return chunks
    
    def add_document(
        self, 
        pdf_path: str, 
        document_name: str,
        chunk_size: int = 500,
        overlap: int = 50
    ) -> int:
        """
        Process and add a PDF document to the vector database
        
        Args:
            pdf_path: Path to PDF file
            document_name: Name/identifier for the document
            chunk_size: Size of text chunks
            overlap: Overlap between chunks
            
        Returns:
            Number of chunks added
        """
        print(f"Processing document: {document_name}")
        
        # Extract text from PDF
        text = self.extract_text_from_pdf(pdf_path)
        print(f"Extracted {len(text)} characters from PDF")
        
        # Split into chunks
        chunks = self.chunk_text(text, chunk_size, overlap)
        print(f"Created {len(chunks)} chunks")
        
        # Generate embeddings
        print("Generating embeddings...")
        embeddings = self.embedding_model.encode(
            chunks, 
            show_progress_bar=True,
            convert_to_numpy=True
        )
        
        # Add to FAISS index
        self.index.add(embeddings.astype('float32'))
        
        # Store chunks with metadata
        for i, chunk in enumerate(chunks):
            self.document_chunks.append({
                'document_name': document_name,
                'chunk_id': len(self.document_chunks) + i,
                'text': chunk
            })
        
        # Save to disk
        self._save_index()
        self._save_chunks()
        
        print(f"Successfully added {len(chunks)} chunks from '{document_name}'")
        return len(chunks)
    
    def search(
        self, 
        query: str, 
        top_k: int = 3
    ) -> List[Dict]:
        """
        Search for relevant document chunks based on query
        
        Args:
            query: Search query
            top_k: Number of top results to return
            
        Returns:
            List of relevant document chunks with metadata
        """
        if self.index.ntotal == 0:
            return []
        
        # Generate query embedding
        query_embedding = self.embedding_model.encode(
            [query],
            convert_to_numpy=True
        ).astype('float32')
        
        # Search in FAISS index
        distances, indices = self.index.search(query_embedding, top_k)
        
        # Retrieve matching chunks
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.document_chunks):
                chunk = self.document_chunks[idx].copy()
                chunk['distance'] = float(distance)
                chunk['relevance_score'] = 1 / (1 + distance)  # Convert distance to score
                results.append(chunk)
        
        return results
    
    def get_stats(self) -> Dict:
        """Get statistics about the vector database"""
        return {
            'total_chunks': self.index.ntotal,
            'total_documents': len(set(c['document_name'] for c in self.document_chunks)),
            'embedding_dimension': self.embedding_dim
        }


# Global RAG instance
_rag_instance: Optional[DocumentRAG] = None


def get_rag_instance() -> DocumentRAG:
    """Get or create global RAG instance"""
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = DocumentRAG()
    return _rag_instance


# --------------------------------------------------
# Parlant Tool for Document Retrieval
# --------------------------------------------------
@p.tool
async def document_guideline_tool(
    context: p.ToolContext,
    query: str
) -> p.ToolResult:
    """
    Search hospital documents for relevant information
    
    This tool searches uploaded hospital documents (SOPs, treatment guidelines,
    discharge policies, etc.) and retrieves relevant information based on the query.
    
    Args:
        context: Parlant tool context
        query: The patient's question or search query
        
    Returns:
        Relevant document excerpts
    """
    try:
        rag = get_rag_instance()
        
        # Check if any documents are loaded
        stats = rag.get_stats()
        if stats['total_chunks'] == 0:
            return p.ToolResult(
                data="No hospital documents have been uploaded yet. Please contact the administrator."
            )
        
        # Search for relevant chunks
        results = rag.search(query, top_k=3)
        
        if not results:
            return p.ToolResult(
                data="No relevant information found in hospital documents."
            )
        
        # Format results
        response = "Based on hospital documents:\n\n"
        for i, result in enumerate(results, 1):
            response += f"[From {result['document_name']}]\n"
            response += f"{result['text']}\n\n"
        
        return p.ToolResult(data=response)
        
    except Exception as e:
        return p.ToolResult(
            data=f"Error searching documents: {str(e)}"
        )


# --------------------------------------------------
# Document Upload Function (For Admin Use)
# --------------------------------------------------
def upload_document(pdf_path: str, document_name: str) -> bool:
    """
    Admin function to upload and process a PDF document
    
    Args:
        pdf_path: Path to the PDF file
        document_name: Name identifier for the document
        
    Returns:
        True if successful, False otherwise
    """
    try:
        rag = get_rag_instance()
        chunks_added = rag.add_document(pdf_path, document_name)
        print(f"✓ Successfully uploaded '{document_name}' ({chunks_added} chunks)")
        return True
    except Exception as e:
        print(f"✗ Error uploading document: {str(e)}")
        return False


def get_document_stats():
    """Get statistics about uploaded documents"""
    rag = get_rag_instance()
    stats = rag.get_stats()
    print("\n📊 Document Database Statistics:")
    print(f"   Total Documents: {stats['total_documents']}")
    print(f"   Total Chunks: {stats['total_chunks']}")
    print(f"   Embedding Dimension: {stats['embedding_dimension']}")
    return stats


# --------------------------------------------------
# Example Usage
# --------------------------------------------------
if __name__ == "__main__":
    # Example: Upload a document
    # upload_document("path/to/hospital_policy.pdf", "Discharge Policy")
    
    # Example: Get stats
    get_document_stats()
    
    # Example: Search
    rag = get_rag_instance()
    results = rag.search("What is the discharge policy?", top_k=3)
    for result in results:
        print(f"\n{result['document_name']}:")
        print(result['text'])
