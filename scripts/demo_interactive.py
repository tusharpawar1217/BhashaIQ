"""Interactive demo script for BhashaIQ."""

import sys
import requests
from pathlib import Path

API_BASE = "http://localhost:8000"

def print_header(text):
    """Print formatted header."""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70)

def print_section(text):
    """Print section separator."""
    print("\n" + "-" * 70)
    print(f"  {text}")
    print("-" * 70)

def check_api():
    """Check if API is running."""
    try:
        response = requests.get(f"{API_BASE}/health", timeout=2)
        return response.status_code == 200
    except:
        return False

def upload_documents():
    """Upload sample documents."""
    print_section("Step 1: Uploading Sample Documents")
    
    docs_dir = Path(__file__).parent.parent / "tests" / "sample_documents"
    
    documents = [
        ("marathi_education.txt", "Maharashtra Education Scheme 2026", "mr"),
        ("hindi_scheme.txt", "PM-KISAN Farmer Scheme", "hi"),
        ("english_policy.txt", "Maharashtra Digital India Policy", "en"),
    ]
    
    for filename, title, lang in documents:
        filepath = docs_dir / filename
        if not filepath.exists():
            print(f"⚠ {filename} not found, skipping...")
            continue
        
        print(f"\n📄 Uploading: {title}")
        
        with open(filepath, 'rb') as f:
            response = requests.post(
                f"{API_BASE}/api/v1/documents/upload",
                files={"file": (filename, f)},
                data={"title": title, "language": lang, "source_type": "government_resolution"}
            )
        
        if response.status_code == 200:
            result = response.json()
            print(f"   ✓ Document ID: {result['document_id']}")
            print(f"   ✓ Language: {result['language']}")
            print(f"   ✓ Chunks: {result['chunk_count']}")
        else:
            print(f"   ✗ Upload failed: {response.text}")
    
    input("\n✓ Documents uploaded. Press Enter to continue...")

def test_queries():
    """Test queries in different languages."""
    print_section("Step 2: Testing Multilingual Queries")
    
    queries = [
        ("Marathi", "महाराष्ट्रात किती नवीन शाळा बांधल्या जातील?"),
        ("Hindi", "योजना में किसानों को कितनी राशि मिलेगी?"),
        ("English", "How many villages will get fiber optic connection?"),
        ("Hinglish", "Smart city development mein kitna budget hai?"),
    ]
    
    for lang_name, query in queries:
        print(f"\n🔍 Testing {lang_name} query:")
        print(f"   Q: {query}")
        
        response = requests.post(
            f"{API_BASE}/api/v1/query",
            json={"query": query, "session_id": "demo"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n   ✓ Detected: {result['detected_language']} ({result['language_confidence']:.2f} confidence)")
            print(f"   ✓ Status: {result['status']}")
            print(f"   ✓ Answer Preview: {result['answer'][:150]}...")
            print(f"   ✓ Citations: {len(result['citations'])} sources")
            print(f"   ✓ Latency: {result['total_latency_ms']}ms")
        else:
            print(f"   ✗ Query failed: {response.text}")
        
        input("\n   Press Enter for next query...")

def show_documents():
    """Show uploaded documents."""
    print_section("Step 3: Viewing Uploaded Documents")
    
    response = requests.get(f"{API_BASE}/api/v1/documents?limit=10")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\n📚 Total documents: {result['total']}\n")
        
        for doc in result['documents']:
            print(f"  ID: {doc['id']}")
            print(f"  Title: {doc['title']}")
            print(f"  Language: {doc['language']}")
            print(f"  Chunks: {doc['chunk_count']}")
            print(f"  Created: {doc['created_at']}")
            print()
    else:
        print(f"✗ Failed to get documents: {response.text}")
    
    input("\n✓ Documents listed. Press Enter to continue...")

def interactive_query():
    """Allow user to enter custom queries."""
    print_section("Step 4: Try Your Own Queries")
    
    print("\nEnter queries in Marathi, Hindi, or English.")
    print("Type 'quit' to exit.\n")
    
    while True:
        query = input("Your query: ").strip()
        
        if query.lower() in ['quit', 'exit', 'q']:
            break
        
        if not query:
            continue
        
        print("\n⏳ Processing...")
        
        response = requests.post(
            f"{API_BASE}/api/v1/query",
            json={"query": query, "session_id": "interactive"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n📊 Results:")
            print(f"  Language: {result['detected_language']}")
            print(f"  Status: {result['status']}")
            print(f"  Confidence: {result['confidence']:.2f}")
            print(f"\n💬 Answer:\n  {result['answer']}\n")
            
            if result['citations']:
                print("📚 Sources:")
                for i, cit in enumerate(result['citations'], 1):
                    print(f"  {i}. {cit['document_title']}")
            
            print(f"\n⏱  Latency: {result['total_latency_ms']}ms")
            print()
        else:
            print(f"✗ Query failed: {response.text}\n")

def main():
    """Run interactive demo."""
    print_header("BhashaIQ Interactive Demo")
    
    print("\nThis demo will:")
    print("  1. Upload 3 sample documents (Marathi, Hindi, English)")
    print("  2. Test multilingual queries")
    print("  3. Show uploaded documents")
    print("  4. Let you try custom queries")
    
    # Check API
    print("\n🔍 Checking if API is running...")
    if not check_api():
        print("\n✗ API is not running!")
        print("\nPlease start the API first:")
        print("  Option 1 (Docker): docker-compose up -d")
        print("  Option 2 (Local):  python src/main.py")
        print("\nThen run this script again.")
        sys.exit(1)
    
    print("✓ API is running at", API_BASE)
    
    input("\nPress Enter to start demo...")
    
    try:
        # Step 1: Upload documents
        upload_documents()
        
        # Step 2: Test queries
        test_queries()
        
        # Step 3: Show documents
        show_documents()
        
        # Step 4: Interactive queries
        interactive_query()
        
        print_header("Demo Complete!")
        print("\nWhat's next?")
        print("  • Run evaluation: python scripts/run_evaluation.py")
        print("  • View API docs: http://localhost:8000/docs")
        print("  • Upload your documents via API")
        print("  • Deploy to production (see DEPLOYMENT.md)")
        
    except KeyboardInterrupt:
        print("\n\n✓ Demo interrupted by user.")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
