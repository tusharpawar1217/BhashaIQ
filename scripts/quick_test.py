"""Quick smoke test for BhashaIQ system."""

import sys
import requests
from pathlib import Path

API_BASE = "http://localhost:8000"


def test_health():
    """Test health endpoint."""
    print("Testing health endpoint...")
    response = requests.get(f"{API_BASE}/health")
    assert response.status_code == 200, "Health check failed"
    print("✓ Health check passed")


def test_api_docs():
    """Test API documentation."""
    print("Testing API docs...")
    response = requests.get(f"{API_BASE}/docs")
    assert response.status_code == 200, "API docs not accessible"
    print("✓ API docs accessible")


def test_query_without_docs():
    """Test query without documents (should handle gracefully)."""
    print("Testing query without documents...")
    response = requests.post(
        f"{API_BASE}/api/v1/query",
        json={
            "query": "Test query",
            "session_id": "test_123"
        }
    )
    assert response.status_code == 200, "Query failed"
    result = response.json()
    # Should abstain or return empty result
    print(f"✓ Query handled: status={result.get('status')}")


def test_document_list():
    """Test document listing."""
    print("Testing document list...")
    response = requests.get(f"{API_BASE}/api/v1/documents")
    assert response.status_code == 200, "Document list failed"
    result = response.json()
    print(f"✓ Document list: {result.get('total', 0)} documents")


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("BhashaIQ Quick Smoke Test")
    print("="*60 + "\n")
    
    try:
        # Check if API is running
        try:
            requests.get(f"{API_BASE}/health", timeout=2)
        except requests.ConnectionError:
            print("✗ API is not running!")
            print("\nStart the API first:")
            print("  python src/main.py")
            print("  OR")
            print("  docker-compose up")
            sys.exit(1)
        
        # Run tests
        test_health()
        test_api_docs()
        test_document_list()
        test_query_without_docs()
        
        print("\n" + "="*60)
        print("✓ All tests passed!")
        print("="*60)
        print("\nNext steps:")
        print("1. Upload documents: python scripts/test_upload.py")
        print("2. Run evaluation: python scripts/run_evaluation.py")
        print("3. View API docs: http://localhost:8000/docs")
        
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
