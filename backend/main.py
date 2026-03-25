from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import os
import uvicorn
from rag_pipeline import CrisisAssistantRAG

app = FastAPI(title="AI Crisis Companion API")

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the RAG system
rag_system = CrisisAssistantRAG()

class ChatRequest(BaseModel):
    query: str
    language: str = "en"

class ChatResponse(BaseModel):
    response: str
    sources: list

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """
    Primary endpoint for chatting with the AI Companion.
    Routes to the RAG pipeline.
    """
    try:
        response_data = rag_system.generate_response(request.query, request.language)
        return response_data
    except Exception as e:
        print(f"Error during chat completion: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/health")
async def health_check():
    """Health check endpoint to ensure API and RAG are alive."""
    return {"status": "active", "rag_initialized": rag_system.vectorstore is not None}

# Mount Frontend static files to serve the web app directly from FastAPI
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
else:
    print("Warning: Frontend directory not found! UI will not be served.")

if __name__ == "__main__":
    print("Starting AI Crisis Companion Server...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
