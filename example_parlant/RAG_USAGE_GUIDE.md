# RAG-Enhanced Healthcare Chatbot - Usage Guide

## 🎯 Overview
Your healthcare chatbot now supports **Retrieval Augmented Generation (RAG)** to answer questions from uploaded hospital documents.

## 📦 Installation

Install all required dependencies:
```powershell
pip install -r requirements.txt
```

## 🚀 How to Use

### Step 1: Upload Hospital Documents (Admin)

Use the admin upload script to add PDF documents:

```powershell
python admin_upload.py "path/to/document.pdf" "Document Name"
```

**Examples:**
```powershell
python admin_upload.py "discharge_policy.pdf" "Discharge Policy"
python admin_upload.py "treatment_guidelines.pdf" "Treatment Guidelines"
python admin_upload.py "hospital_sop.pdf" "Standard Operating Procedures"
```

### Step 2: Check Document Status

View current documents in the system:
```powershell
python admin_upload.py
```

### Step 3: Run the Chatbot

Start the healthcare agent:
```powershell
python heathcare.py
```

## 💡 How It Works

### Document Processing Flow:
1. **Upload**: Admin uploads PDF document
2. **Extract**: Text is extracted from PDF
3. **Chunk**: Text is split into manageable chunks (500 chars with 50 char overlap)
4. **Embed**: Chunks are converted to vector embeddings using Sentence Transformers
5. **Store**: Embeddings are stored in FAISS vector database

### Query Processing Flow:
1. **Patient asks**: Question about hospital procedures/policies
2. **Detect**: Agent recognizes it matches document guideline condition
3. **Search**: Query is converted to embedding and searches FAISS database
4. **Retrieve**: Top 3 most relevant chunks are retrieved
5. **Respond**: Agent generates response using retrieved document content

## 🎯 What Questions Can Be Answered?

The chatbot will use uploaded documents when patients ask about:
- Hospital processes
- Treatment procedures
- Discharge policies
- Standard Operating Procedures (SOPs)
- Any other information in uploaded documents

## 🔧 Technical Details

### Libraries Used:
- **pypdf**: PDF text extraction
- **sentence-transformers**: Text embeddings (model: all-MiniLM-L6-v2)
- **faiss-cpu**: Vector similarity search
- **parlant.sdk**: Agent framework

### Storage Location:
- Vector database: `parlant-data/vector_store/faiss.index`
- Document chunks: `parlant-data/vector_store/chunks.pkl`

### Key Features:
- ✅ Modular architecture (document_tool.py)
- ✅ Persistent storage (survives restarts)
- ✅ Semantic search (understanding, not keyword matching)
- ✅ Integrates with existing Parlant guidelines
- ✅ Easy document management

## 📝 Example Interaction

**Patient**: "What is the discharge policy?"

**Agent Response**:
```
Based on hospital documents:

[From Discharge Policy]
Discharge procedures must be initiated 24 hours before planned discharge. 
The attending physician must complete discharge summary and medication 
reconciliation. Patients must receive written discharge instructions...

[From Treatment Guidelines]
Post-treatment discharge requires verification of stable vital signs...
```

## 🔍 Advanced Usage

### Customize Chunk Size:
Edit `document_tool.py`:
```python
rag.add_document(pdf_path, document_name, chunk_size=1000, overlap=100)
```

### Change Number of Results:
Edit `document_tool.py` in `document_guideline_tool`:
```python
results = rag.search(query, top_k=5)  # Default is 3
```

### Use Different Embedding Model:
Edit `document_tool.py`:
```python
DocumentRAG(embedding_model="paraphrase-MiniLM-L6-v2")
```

## 🎓 Benefits

1. **Dynamic Knowledge**: Add new documents without changing code
2. **Accurate Responses**: Based on actual hospital documents
3. **Contextual**: Uses semantic search for better understanding
4. **Scalable**: Can handle multiple large documents
5. **Hybrid Approach**: Combines predefined guidelines + document retrieval

## 🛠️ Troubleshooting

### No documents found error:
- Make sure you uploaded at least one PDF using `admin_upload.py`

### PDF extraction fails:
- Ensure PDF is not password protected
- Check PDF contains actual text (not scanned images)

### Slow embedding generation:
- First run downloads the model (~100MB)
- Subsequent runs are much faster

## 📞 Support

The chatbot maintains all original functionality:
- Appointment scheduling
- Lab results
- Insurance information
- Phone number/hours
- Human escalation

Now enhanced with document-based knowledge retrieval!
