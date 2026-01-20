from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Dict, Any
import os
from dotenv import load_dotenv
from simple_rag import SimpleRAGChatbot
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="HR Policy RAG Chatbot API", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for PDF access
app.mount("/pdfs", StaticFiles(directory="../data/pdfs"), name="pdfs")

# Pydantic models
class QuestionRequest(BaseModel):
    question: str

class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    question: str

# Global chatbot instance
chatbot = None

@app.on_event("startup")
async def startup_event():
    """Initialize the RAG chatbot on startup"""
    global chatbot
    try:
        openai_api_key = os.getenv("OPENAI_API_KEY")
        if not openai_api_key:
            logger.error("OPENAI_API_KEY not found in environment variables")
            raise ValueError("OPENAI_API_KEY is required")
        
        # Path to PDF directory
        pdf_directory = "../data/pdfs"
        
        # Initialize chatbot
        logger.info("Initializing RAG chatbot...")
        chatbot = SimpleRAGChatbot(openai_api_key, pdf_directory)
        logger.info("RAG chatbot initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize chatbot: {str(e)}")
        raise

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "HR Policy RAG Chatbot API is running"}

@app.get("/health")
async def health_check():
    """Health check with chatbot status"""
    return {
        "status": "healthy",
        "chatbot_initialized": chatbot is not None
    }

@app.get("/documents")
async def get_documents():
    """Get list of available documents in the knowledge base"""
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    try:
        documents = chatbot.get_available_documents()
        return {"documents": documents}
    except Exception as e:
        logger.error(f"Error getting documents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ask", response_model=ChatResponse)
async def ask_question(request: QuestionRequest):
    """Ask a question to the RAG chatbot"""
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    try:
        logger.info(f"Processing question: {request.question}")
        result = chatbot.ask_question(request.question)
        
        return ChatResponse(
            answer=result["answer"],
            sources=result["sources"],
            question=result["question"]
        )
        
    except Exception as e:
        logger.error(f"Error processing question: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")

@app.post("/chat")
async def chat_endpoint(request: QuestionRequest):
    """Alternative chat endpoint with simpler response format"""
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    try:
        result = chatbot.ask_question(request.question)
        return result
        
    except Exception as e:
        logger.error(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/admin/status")
async def get_admin_status():
    """Get comprehensive status of the RAG system"""
    if not chatbot:
        raise HTTPException(status_code=500, detail="Chatbot not initialized")
    
    try:
        status = chatbot.get_system_status()
        return status
        
    except Exception as e:
        logger.error(f"Error getting admin status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/admin/rebuild")
async def rebuild_database():
    """Rebuild the vector database from scratch"""
    global chatbot
    
    try:
        logger.info("Starting database rebuild...")
        
        if chatbot:
            # Get the same configuration
            openai_api_key = os.getenv("OPENAI_API_KEY")
            if not openai_api_key:
                raise ValueError("OPENAI_API_KEY is required for rebuild")
            
            pdf_directory = "../data/pdfs"
            
            # Reinitialize chatbot (this will rebuild the database)
            chatbot = SimpleRAGChatbot(openai_api_key, pdf_directory)
            
        logger.info("Database rebuild completed successfully")
        return {"status": "success", "message": "Database rebuilt successfully"}
        
    except Exception as e:
        logger.error(f"Error rebuilding database: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error rebuilding database: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
