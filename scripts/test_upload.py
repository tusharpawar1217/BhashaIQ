"""Test script to upload sample documents to BhashaIQ."""

import os
import requests
from pathlib import Path

API_BASE_URL = "http://localhost:8000/api/v1"


def upload_document(filepath: str, title: str, language: str, source_type: str):
    """Upload a document to BhashaIQ.
    
    Args:
        filepath: Path to document file
        title: Document title
        language: Document language (mr/hi/en)
        source_type: Type of document
    """
    url = f"{API_BASE_URL}/documents/upload"
    
    with open(filepath, 'rb') as f:
        files = {'file': (os.path.basename(filepath), f)}
        data = {
            'title': title,
            'language': language,
            'source_type': source_type,
            'department': 'Test Department'
        }
        
        print(f"\nUploading: {title}")
        print(f"Language: {language}")
        print(f"File: {filepath}")
        
        response = requests.post(url, files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Success! Document ID: {result['document_id']}")
            print(f"  Detected Language: {result['language']}")
            print(f"  Chunks Created: {result['chunk_count']}")
            print(f"  Status: {result['status']}")
        else:
            print(f"✗ Failed: {response.status_code}")
            print(f"  Error: {response.text}")


def test_query(query: str, session_id: str = "test_session"):
    """Test a query against BhashaIQ.
    
    Args:
        query: Query text
        session_id: Session identifier
    """
    url = f"{API_BASE_URL}/query"
    
    data = {
        'query': query,
        'session_id': session_id
    }
    
    print(f"\n{'='*60}")
    print(f"Query: {query}")
    print(f"{'='*60}")
    
    response = requests.post(url, json=data)
    
    if response.status_code == 200:
        result = response.json()
        print(f"\nDetected Language: {result['detected_language']} ({result['language_confidence']:.2f} confidence)")
        print(f"Script: {result['script']}")
        print(f"Status: {result['status']}")
        print(f"Confidence: {result['confidence']:.2f}")
        print(f"\nAnswer:\n{result['answer']}")
        
        if result['citations']:
            print(f"\nCitations ({len(result['citations'])}):")
            for i, cit in enumerate(result['citations'], 1):
                print(f"{i}. {cit['document_title']} (relevance: {cit['relevance_score']:.2f})")
        
        print(f"\nLatency: {result['total_latency_ms']}ms")
        print(f"Tokens: {result['input_tokens']} in, {result['output_tokens']} out")
    else:
        print(f"✗ Query failed: {response.status_code}")
        print(f"  Error: {response.text}")


def main():
    """Main test function."""
    print("BhashaIQ Document Upload and Query Test")
    print("=" * 60)
    
    # Check if API is running
    try:
        health_response = requests.get(f"{API_BASE_URL}/health")
        if health_response.status_code == 200:
            print("✓ API is running")
        else:
            print("✗ API health check failed")
            return
    except requests.ConnectionError:
        print("✗ Cannot connect to API. Make sure the server is running at http://localhost:8000")
        return
    
    # Get sample documents directory
    script_dir = Path(__file__).parent
    docs_dir = script_dir.parent / "tests" / "sample_documents"
    
    if not docs_dir.exists():
        print(f"✗ Sample documents directory not found: {docs_dir}")
        return
    
    # Upload sample documents
    print("\n" + "=" * 60)
    print("UPLOADING SAMPLE DOCUMENTS")
    print("=" * 60)
    
    documents = [
        {
            'filepath': str(docs_dir / "marathi_education.txt"),
            'title': "Maharashtra Education Scheme 2026",
            'language': "mr",
            'source_type': "government_resolution"
        },
        {
            'filepath': str(docs_dir / "hindi_scheme.txt"),
            'title': "PM-KISAN Farmer Welfare Scheme",
            'language': "hi",
            'source_type': "policy_document"
        },
        {
            'filepath': str(docs_dir / "english_policy.txt"),
            'title': "Maharashtra Digital India Initiative",
            'language': "en",
            'source_type': "policy_document"
        }
    ]
    
    for doc in documents:
        if os.path.exists(doc['filepath']):
            upload_document(**doc)
        else:
            print(f"✗ File not found: {doc['filepath']}")
    
    # Test queries
    print("\n" + "=" * 60)
    print("TESTING QUERIES")
    print("=" * 60)
    
    test_queries = [
        "महाराष्ट्रात किती शाळा बांधल्या जातील?",  # Marathi
        "शिष्यवृत्ती किती रुपये दिली जाईल?",  # Marathi
        "किसान सम्मान निधि योजना में कितनी राशि मिलेगी?",  # Hindi
        "What is the budget for smart city development?",  # English
        "Digital literacy training target kitna hai?",  # Hinglish
    ]
    
    for query in test_queries:
        test_query(query)
    
    print("\n" + "=" * 60)
    print("TEST COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
