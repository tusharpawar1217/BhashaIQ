"""
API client for communicating with backend services.
"""

import logging

import requests

logger = logging.getLogger(__name__)

# Backend service URL
PYTHON_BASE_URL = "http://api:8000"  # Docker internal network


def query_backend(query: str, session_id: str) -> str:
    """
    Send a query to the RAG backend.

    Args:
        query: The user's query text.
        session_id: Session identifier for tracking conversation.

    Returns:
        Response text from the backend or error message.
    """
    url = f"{PYTHON_BASE_URL}/rag/query"
    logger.info(f"Calling: {url}")

    try:
        response = requests.post(
            url,
            json={"query": query, "session_id": session_id},
            timeout=30
        )

        if response.status_code == 200:
            return response.json()["result"]["content"]
        else:
            return f"Error: {response.status_code} - {response.text}"
    except requests.RequestException as e:
        logger.error(f"Request failed: {e}")
        return f"Connection error: {str(e)}"


def document_upload_rag(file, description: str) -> bool:
    """
    Upload a document to the RAG system.

    Args:
        file: File object to upload.
        description: Description of the document.

    Returns:
        True if upload succeeds, False otherwise.
    """
    headers = {
        "X-Description": description
    }
    url = f"{PYTHON_BASE_URL}/rag/documents/upload"

    if file:
        try:
            files = {"file": (file.name, file, file.type)}
            response = requests.post(url, files=files, headers=headers, timeout=60)
            logger.info(f"Upload response: {response.status_code}")

            if response.status_code == 200:
                return True
            else:
                logger.error(f"Upload failed: {response.text}")
                return False
        except requests.RequestException as e:
            logger.error(f"Upload request failed: {e}")
            return False

    return False

