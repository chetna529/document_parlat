"""
Test script for Document Upload API
Shows how to interact with the API using Python requests
"""

import requests
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:8000"


def test_health():
    """Test health check endpoint"""
    print("\n1️⃣  Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")


def test_upload_document(pdf_path: str, document_name: str):
    """Test document upload"""
    print(f"\n2️⃣  Uploading document: {document_name}")
    
    with open(pdf_path, 'rb') as f:
        files = {'file': (Path(pdf_path).name, f, 'application/pdf')}
        data = {'document_name': document_name}
        
        response = requests.post(
            f"{BASE_URL}/upload-document",
            files=files,
            data=data
        )
    
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")


def test_get_stats():
    """Test getting document statistics"""
    print("\n3️⃣  Getting document statistics...")
    response = requests.get(f"{BASE_URL}/document-stats")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}")


def test_list_documents():
    """Test listing all documents"""
    print("\n4️⃣  Listing all documents...")
    response = requests.get(f"{BASE_URL}/list-documents")
    print(f"   Status: {response.status_code}")
    data = response.json()
    
    if data['documents']:
        print(f"   Total Documents: {data['total_documents']}")
        for doc in data['documents']:
            print(f"   - {doc['document_name']}: {doc['chunk_count']} chunks")
    else:
        print("   No documents found")


def test_search(query: str, top_k: int = 3):
    """Test document search"""
    print(f"\n5️⃣  Searching for: '{query}'")
    
    response = requests.post(
        f"{BASE_URL}/search",
        data={'query': query, 'top_k': top_k}
    )
    
    print(f"   Status: {response.status_code}")
    data = response.json()
    
    if data['results']:
        print(f"   Found {data['results_count']} results:")
        for i, result in enumerate(data['results'], 1):
            print(f"\n   Result {i}:")
            print(f"   Document: {result['document_name']}")
            print(f"   Relevance: {result['relevance_score']:.3f}")
            print(f"   Text: {result['text'][:150]}...")
    else:
        print("   No results found")


if __name__ == "__main__":
    print("=" * 70)
    print("🧪 Testing Document Upload API")
    print("=" * 70)
    print("\n⚠️  Make sure the API is running: python document_api.py")
    input("   Press Enter to continue...")
    
    try:
        # Test 1: Health check
        test_health()
        
        # Test 2: Upload a document (you'll need to provide a real PDF path)
        # Uncomment and modify the path below:
        # test_upload_document("sample_discharge_policy.pdf", "Discharge Policy")
        
        # Test 3: Get statistics
        test_get_stats()
        
        # Test 4: List documents
        test_list_documents()
        
        # Test 5: Search
        # Uncomment to test search:
        # test_search("What is the discharge policy?")
        
        print("\n" + "=" * 70)
        print("✅ API Testing Complete!")
        print("=" * 70)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to API")
        print("   Make sure the API is running: python document_api.py")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
