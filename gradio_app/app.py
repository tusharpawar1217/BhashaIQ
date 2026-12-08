"""
Gradio Frontend for Adaptive RAG System
Provides chat interface and document upload functionality
"""
import gradio as gr
import requests
from typing import List, Tuple
import os

# API Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://api:8000")

def query_chat(message: str, history: List[Tuple[str, str]]) -> str:
    """Send query to RAG backend and get response"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/query",
            json={"query": message},
            timeout=120
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get("answer", "No answer received")
        else:
            return f"Error: {response.status_code} - {response.text}"
            
    except requests.exceptions.RequestException as e:
        return f"Connection error: {str(e)}"

def upload_documents(files) -> str:
    """Upload documents to RAG system"""
    if not files:
        return "No files selected"
    
    try:
        uploaded_files = []
        for file in files:
            with open(file.name, 'rb') as f:
                file_content = f.read()
                file_name = os.path.basename(file.name)
                
                files_data = {
                    'files': (file_name, file_content, 'application/octet-stream')
                }
                
                response = requests.post(
                    f"{API_BASE_URL}/upload",
                    files=files_data,
                    timeout=300
                )
                
                if response.status_code == 200:
                    uploaded_files.append(file_name)
                else:
                    return f"Upload failed for {file_name}: {response.text}"
        
        return f"✅ Successfully uploaded {len(uploaded_files)} file(s): {', '.join(uploaded_files)}"
        
    except Exception as e:
        return f"Upload error: {str(e)}"

def check_api_health() -> str:
    """Check if API backend is accessible"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            return "🟢 API Connected"
        else:
            return f"🟡 API responded with status {response.status_code}"
    except:
        return "🔴 API Unavailable"

# Build Gradio Interface
with gr.Blocks(title="Adaptive RAG System", theme=gr.themes.Soft()) as app:
    
    gr.Markdown("""
    # 🤖 Adaptive RAG System
    ### Intelligent Document Q&A with Gemini AI
    """)
    
    with gr.Row():
        api_status = gr.Textbox(
            label="Backend Status",
            value=check_api_health(),
            interactive=False,
            scale=1
        )
    
    with gr.Tabs():
        # Chat Tab
        with gr.Tab("💬 Chat"):
            gr.Markdown("""
            Ask questions about your uploaded documents. The system will intelligently:
            - Route queries to the best answering method
            - Retrieve relevant document chunks
            - Generate accurate answers using Gemini AI
            """)
            
            chatbot = gr.Chatbot(
                label="Conversation",
                height=500,
                show_copy_button=True
            )
            
            msg = gr.Textbox(
                label="Your Question",
                placeholder="Ask anything about your documents...",
                lines=2
            )
            
            with gr.Row():
                submit_btn = gr.Button("Send", variant="primary")
                clear_btn = gr.Button("Clear Chat")
            
            submit_btn.click(
                fn=query_chat,
                inputs=[msg, chatbot],
                outputs=chatbot
            ).then(
                lambda: "",
                outputs=msg
            )
            
            msg.submit(
                fn=query_chat,
                inputs=[msg, chatbot],
                outputs=chatbot
            ).then(
                lambda: "",
                outputs=msg
            )
            
            clear_btn.click(lambda: None, outputs=chatbot)
        
        # Upload Tab
        with gr.Tab("📄 Upload Documents"):
            gr.Markdown("""
            Upload documents to build your knowledge base. Supported formats:
            - PDF files
            - Text documents
            - Markdown files
            """)
            
            file_upload = gr.File(
                label="Select Files",
                file_count="multiple",
                file_types=[".pdf", ".txt", ".md"]
            )
            
            upload_btn = gr.Button("Upload to RAG System", variant="primary")
            upload_status = gr.Textbox(label="Upload Status", lines=3)
            
            upload_btn.click(
                fn=upload_documents,
                inputs=file_upload,
                outputs=upload_status
            )
        
        # Info Tab
        with gr.Tab("ℹ️ System Info"):
            gr.Markdown("""
            ## About Adaptive RAG
            
            This system uses:
            - **LLM**: Google Gemini 1.5 Flash (FREE API)
            - **Vector DB**: Qdrant for semantic search
            - **Storage**: MongoDB for chat history
            - **Framework**: LangGraph for adaptive routing
            
            ### Features
            - Intelligent query routing
            - Document relevance grading
            - Answer verification and self-correction
            - Persistent chat history
            
            ### Backend URL
            `""" + API_BASE_URL + """`
            """)

if __name__ == "__main__":
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )
