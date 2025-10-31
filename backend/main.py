"""
FastAPI application for Legal Document Filler
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Dict, Any
import uuid
from pathlib import Path

from services.document_parser import DocumentParser
from services.ai_service import AIService
from services.document_generator import DocumentGenerator
import config

# Initialize FastAPI app
app = FastAPI(title=config.API_TITLE, version=config.API_VERSION)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory
UPLOAD_DIR = Path(config.UPLOAD_DIR)
UPLOAD_DIR.mkdir(exist_ok=True)

# Store session data in memory (in production, use Redis or database)
sessions: Dict[str, Dict] = {}

# Initialize services
document_parser = DocumentParser()
ai_service = AIService(api_key=config.OPENAI_API_KEY, model=config.OPENAI_MODEL)
document_generator = DocumentGenerator()


# ============================================================================
# Request/Response Models
# ============================================================================

class ChatRequest(BaseModel):
    session_id: str
    message: str


class GenerateRequest(BaseModel):
    session_id: str
    filled_values: Dict[str, Any]


# ============================================================================
# Helper Functions
# ============================================================================

def get_session(session_id: str) -> Dict:
    """
    Retrieve session or raise 404
    
    Args:
        session_id: The session ID to retrieve
        
    Returns:
        Session data dictionary
        
    Raises:
        HTTPException: If session not found
    """
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    return sessions[session_id]


def calculate_progress(filled_count: int, total_count: int) -> float:
    """Calculate completion progress percentage"""
    return (filled_count / total_count * 100) if total_count > 0 else 0


def validate_file(file: UploadFile, file_content: bytes) -> None:
    """
    Validate uploaded file
    
    Args:
        file: The uploaded file
        file_content: File content bytes
        
    Raises:
        HTTPException: If validation fails
    """
    # Check file extension
    if not any(file.filename.endswith(ext) for ext in config.ALLOWED_EXTENSIONS):
        raise HTTPException(
            status_code=400, 
            detail=f"Only {', '.join(config.ALLOWED_EXTENSIONS)} files are supported"
        )
    
    # Check file size
    if len(file_content) > config.MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=400, 
            detail=f"File size exceeds {config.MAX_FILE_SIZE_MB}MB limit"
        )


def cleanup_files(session_id: str) -> None:
    """Clean up files associated with a session"""
    original_file = Path(sessions[session_id]["original_file"])
    completed_file = UPLOAD_DIR / f"{session_id}_completed.docx"
    
    if original_file.exists():
        original_file.unlink()
    if completed_file.exists():
        completed_file.unlink()


# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": config.API_TITLE, "status": "running", "version": config.API_VERSION}


@app.post("/api/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a .docx file and analyze it for placeholders
    
    Args:
        file: The uploaded .docx file
        
    Returns:
        Session info with identified placeholders
    """
    # Read and validate file
    file_content = await file.read()
    validate_file(file, file_content)
    
    # Generate session ID and save file
    session_id = str(uuid.uuid4())
    file_path = UPLOAD_DIR / f"{session_id}_original.docx"
    
    try:
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Parse document and identify placeholders
        document_text = document_parser.extract_text(file_path)
        placeholders = await ai_service.identify_placeholders(document_text)
        
        # Store session data
        sessions[session_id] = {
            "original_file": str(file_path),
            "filename": file.filename,
            "document_text": document_text,
            "placeholders": placeholders,
            "filled_values": {}
        }
        
        return {
            "session_id": session_id,
            "filename": file.filename,
            "placeholders": placeholders,
            "document_preview": document_text[:500] + "..." if len(document_text) > 500 else document_text
        }
    
    except Exception as e:
        # Clean up file on error
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    Handle conversational filling of placeholders
    
    Args:
        request: Chat request with session ID and message
        
    Returns:
        AI response with extracted values and progress
    """
    session = get_session(request.session_id)
    
    try:
        # Get AI response
        response = await ai_service.process_chat(
            message=request.message,
            placeholders=session["placeholders"],
            filled_values=session["filled_values"]
        )
        
        # Update filled values if any were extracted
        if response.get("extracted_values"):
            session["filled_values"].update(response["extracted_values"])
        
        # Calculate remaining placeholders
        remaining_placeholders = [
            p for p in session["placeholders"] 
            if p["name"] not in session["filled_values"]
        ]
        
        return {
            "response": response["message"],
            "extracted_values": response.get("extracted_values", {}),
            "remaining_placeholders": remaining_placeholders,
            "progress": calculate_progress(
                len(session["filled_values"]), 
                len(session["placeholders"])
            )
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")


@app.post("/api/generate")
async def generate_document(request: GenerateRequest):
    """
    Generate the final document with filled values
    
    Args:
        request: Generate request with session ID and filled values
        
    Returns:
        Success message with download ID
    """
    session = get_session(request.session_id)
    
    # Update filled values
    session["filled_values"].update(request.filled_values)
    
    try:
        # Generate new document
        output_path = UPLOAD_DIR / f"{request.session_id}_completed.docx"
        document_generator.generate(
            original_path=session["original_file"],
            placeholders=session["placeholders"],
            filled_values=session["filled_values"],
            output_path=output_path
        )
        
        return {
            "message": "Document generated successfully",
            "download_id": request.session_id
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating document: {str(e)}")


@app.get("/api/download/{session_id}")
async def download_document(session_id: str):
    """
    Download the completed document
    
    Args:
        session_id: The session ID
        
    Returns:
        FileResponse with the completed document
    """
    session = get_session(session_id)
    file_path = UPLOAD_DIR / f"{session_id}_completed.docx"
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Generated document not found")
    
    # Generate completed filename
    completed_filename = session["filename"].replace(".docx", "_completed.docx")
    
    return FileResponse(
        path=file_path,
        filename=completed_filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


@app.delete("/api/session/{session_id}")
async def cleanup_session(session_id: str):
    """
    Clean up session files
    
    Args:
        session_id: The session ID to clean up
        
    Returns:
        Success message
    """
    get_session(session_id)  # Validate session exists
    
    cleanup_files(session_id)
    del sessions[session_id]
    
    return {"message": "Session cleaned up successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
