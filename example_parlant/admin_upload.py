#!/usr/bin/env python3
"""
Admin Document Upload Script
Use this script to upload hospital documents (PDFs) to the RAG system
"""

import sys
from pathlib import Path
from document_tool import upload_document, get_document_stats

def main():
    print("=" * 70)
    print("🏥 HOSPITAL DOCUMENT UPLOAD SYSTEM")
    print("=" * 70)
    
    # Check if PDF path is provided
    if len(sys.argv) < 3:
        print("\n📝 Usage:")
        print(f"   python admin_upload.py <pdf_path> <document_name>")
        print("\n📚 Example:")
        print('   python admin_upload.py "discharge_policy.pdf" "Discharge Policy"')
        print('   python admin_upload.py "treatment_sop.pdf" "Treatment SOP"')
        print("\n")
        get_document_stats()
        return
    
    pdf_path = sys.argv[1]
    document_name = sys.argv[2]
    
    # Validate PDF file exists
    if not Path(pdf_path).exists():
        print(f"\n❌ Error: File not found: {pdf_path}")
        return
    
    if not pdf_path.lower().endswith('.pdf'):
        print(f"\n❌ Error: File must be a PDF")
        return
    
    # Upload document
    print(f"\n📤 Uploading document...")
    print(f"   File: {pdf_path}")
    print(f"   Name: {document_name}")
    print()
    
    success = upload_document(pdf_path, document_name)
    
    if success:
        print(f"\n✅ Document uploaded successfully!")
        get_document_stats()
    else:
        print(f"\n❌ Document upload failed!")


if __name__ == "__main__":
    main()
