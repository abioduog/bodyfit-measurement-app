"""
FastAPI Backend for Body Measurement App
Hybrid ML/CV processing with Nigerian market optimization
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Dict, List, Literal
import asyncio
import aiofiles
import os
import uuid
from datetime import datetime, timedelta
import json
import re
from contextlib import asynccontextmanager
import logging

from measurement_processor import HybridMeasurementProcessor, ProcessingMode, MeasurementResult

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security
security = HTTPBearer()

# In-memory storage for demo (replace with PostgreSQL in production)
sessions_db = {}
users_db = {}
processing_jobs = {}

class SessionCreate(BaseModel):
    """Create new measurement session"""
    client_name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., pattern=r'^\+234[789]\d{9}$')  # Nigerian phone format
    email: Optional[EmailStr] = None
    location: Optional[str] = Field(None, max_length=100)
    height_cm: float = Field(..., ge=120, le=220)
    garment_type: Literal["suit", "dress", "shirt", "pants", "blazer"] = "suit"
    processing_mode: ProcessingMode = ProcessingMode.HYBRID_VALIDATION
    units: Literal["cm"] = "cm"  # Fixed to cm for Nigerian market

class SessionResponse(BaseModel):
    """Session creation response"""
    session_id: str
    short_id: str
    whatsapp_link: str
    client_name: str
    expires_at: datetime
    estimated_cost_naira: float

class PhotoUpload(BaseModel):
    """Photo upload metadata"""
    view_type: Literal["front", "side", "back", "arm_relaxed"]
    validation_passed: bool = False

class TapeMeasurement(BaseModel):
    """Manual tape measurement override"""
    measurement_key: str
    value_cm: float
    photo_url: Optional[str] = None

class ProcessingStatus(BaseModel):
    """Processing job status"""
    job_id: str
    session_id: str
    status: Literal["pending", "processing", "completed", "failed"]
    progress_percentage: int
    current_step: str
    estimated_completion: Optional[datetime]
    result: Optional[MeasurementResult] = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("🚀 Starting BodyFit Measurement API")
    
    # Initialize measurement processor
    app.state.processor = HybridMeasurementProcessor(
        gemini_api_key=os.getenv("GEMINI_API_KEY")
    )
    
    # Create uploads directory
    os.makedirs("uploads", exist_ok=True)
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down BodyFit Measurement API")

# Initialize FastAPI app
app = FastAPI(
    title="BodyFit Measurement API",
    description="Photo-based body measurement system with ML/CV processing",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware for Nigerian domains and ngrok tunnels
def get_cors_origins():
    """Get CORS origins from environment or use defaults"""
    default_origins = [
        "http://localhost:4156",
        "http://localhost:9156", 
        "https://bodyfit.ng",
        "https://www.bodyfit.ng",
        "https://app.bodyfit.ng"
    ]
    
    # Check for environment variable first
    cors_origins_env = os.getenv('CORS_ORIGINS', '')
    if cors_origins_env:
        env_origins = [origin.strip() for origin in cors_origins_env.split(',') if origin.strip()]
        return env_origins
    
    return default_origins

def is_allowed_origin(origin: str) -> bool:
    """Check if origin is allowed, including ngrok patterns"""
    allowed_origins = get_cors_origins()
    
    # Exact match check
    if origin in allowed_origins:
        return True
    
    # Pattern matching for ngrok domains
    if origin and (origin.endswith('.ngrok.io') or origin.endswith('.ngrok-free.app')):
        return True
    
    return False

# Custom CORS handling for ngrok compatibility
@app.middleware("http")
async def cors_handler(request, call_next):
    origin = request.headers.get("origin")
    
    response = await call_next(request)
    
    if origin and is_allowed_origin(origin):
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Allow-Methods"] = "*"
        response.headers["Access-Control-Allow-Headers"] = "*"
    
    return response

# Standard CORS middleware as fallback
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Utility functions
def generate_short_id() -> str:
    """Generate short alphanumeric ID for WhatsApp links"""
    import random
    import string
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def create_whatsapp_link(phone: str, session_id: str, client_name: str) -> str:
    """Create WhatsApp share link with Nigerian optimization"""
    clean_phone = re.sub(r'[^\d]', '', phone)
    if clean_phone.startswith('234'):
        clean_phone = clean_phone[3:]  # Remove country code
    elif clean_phone.startswith('0'):
        clean_phone = clean_phone[1:]  # Remove leading zero
    
    # Add country code back
    full_phone = f"234{clean_phone}"
    
    message = f"""Hello {client_name}! 👋

Your BodyFit measurement session is ready:

📏 *Session ID:* {session_id}
🔗 *Direct Link:* https://bodyfit.ng/s/{session_id}

*Steps:*
1️⃣ Print calibration sheet (A4, 100% scale)
2️⃣ Take 4 photos (Front, Side, Back, Arm-relaxed)
3️⃣ Submit within 7 days

Need help? Reply to this message.

*BodyFit Team* 🇳🇬"""
    
    import urllib.parse
    return f"https://wa.me/{full_phone}?text={urllib.parse.quote(message)}"

async def save_uploaded_file(file: UploadFile, session_id: str, view_type: str) -> str:
    """Save uploaded file and return path"""
    file_extension = file.filename.split('.')[-1] if file.filename else 'jpg'
    filename = f"{session_id}_{view_type}_{int(datetime.utcnow().timestamp())}.{file_extension}"
    file_path = f"uploads/{filename}"
    
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    return file_path

def estimate_processing_cost(mode: ProcessingMode, num_photos: int = 4) -> float:
    """Estimate processing cost in Nigerian Naira"""
    cost_per_photo = {
        ProcessingMode.LOCAL_ONLY: 0,
        ProcessingMode.HYBRID_VALIDATION: 2.06,  # ~₦8.25 / 4 photos
        ProcessingMode.PREMIUM_CLOUD: 6.25  # ~₦25 / 4 photos
    }
    return cost_per_photo.get(mode, 0) * num_photos

# Authentication (simplified for demo)
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user from JWT token (simplified)"""
    # In production, validate JWT token here
    return {"user_id": "demo_user", "role": "admin"}

# API Routes

@app.get("/")
async def root():
    """API health check"""
    return {
        "message": "BodyFit Measurement API",
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.utcnow(),
        "features": [
            "Photo-based body measurements",
            "MediaPipe + Gemini Vision hybrid processing",
            "Nigerian market optimized",
            "WhatsApp integration",
            "Cost-effective pricing"
        ]
    }

@app.post("/api/v1/sessions", response_model=SessionResponse)
async def create_session(session_data: SessionCreate):
    """Create new measurement session"""
    try:
        # Generate IDs
        session_id = f"sess_{uuid.uuid4().hex[:12]}"
        short_id = generate_short_id()
        
        # Calculate estimated cost
        estimated_cost = estimate_processing_cost(session_data.processing_mode)
        
        # Create WhatsApp link
        whatsapp_link = create_whatsapp_link(
            session_data.phone, 
            short_id, 
            session_data.client_name
        )
        
        # Store session
        session = {
            "id": session_id,
            "short_id": short_id,
            "client_name": session_data.client_name,
            "phone": session_data.phone,
            "email": session_data.email,
            "location": session_data.location,
            "height_cm": session_data.height_cm,
            "garment_type": session_data.garment_type,
            "processing_mode": session_data.processing_mode,
            "units": session_data.units,
            "status": "pending",
            "created_at": datetime.utcnow(),
            "expires_at": datetime.utcnow() + timedelta(days=7),
            "photos": {},
            "tape_measurements": {},
            "measurements": None,
            "processing_cost": 0,
            "whatsapp_shared": False
        }
        
        sessions_db[session_id] = session
        
        return SessionResponse(
            session_id=session_id,
            short_id=short_id,
            whatsapp_link=whatsapp_link,
            client_name=session_data.client_name,
            expires_at=session["expires_at"],
            estimated_cost_naira=estimated_cost
        )
        
    except Exception as e:
        logger.error(f"Session creation error: {e}")
        raise HTTPException(status_code=500, detail="Failed to create session")

@app.get("/api/v1/sessions")
async def list_sessions(
    status: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: dict = Depends(get_current_user)
):
    """List measurement sessions with filtering"""
    try:
        # Filter sessions
        filtered_sessions = []
        for session in sessions_db.values():
            if status and session["status"] != status:
                continue
            filtered_sessions.append(session)
        
        # Sort by created_at descending
        filtered_sessions.sort(key=lambda x: x["created_at"], reverse=True)
        
        # Paginate
        paginated_sessions = filtered_sessions[offset:offset + limit]
        
        return {
            "sessions": paginated_sessions,
            "total": len(filtered_sessions),
            "limit": limit,
            "offset": offset
        }
        
    except Exception as e:
        logger.error(f"Session listing error: {e}")
        raise HTTPException(status_code=500, detail="Failed to list sessions")

@app.get("/api/v1/sessions/{session_id}")
async def get_session(session_id: str):
    """Get session details"""
    if session_id not in sessions_db:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return sessions_db[session_id]

@app.post("/api/v1/sessions/{session_id}/upload")
async def upload_photo(
    session_id: str,
    view_type: str = Form(...),
    file: UploadFile = File(...),
):
    """Upload photo for measurement session"""
    try:
        # Validate session
        if session_id not in sessions_db:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions_db[session_id]
        
        # Check if session is expired
        if datetime.utcnow() > session["expires_at"]:
            raise HTTPException(status_code=410, detail="Session expired")
        
        # Validate view type
        valid_views = ["front", "side", "back", "arm_relaxed"]
        if view_type not in valid_views:
            raise HTTPException(status_code=400, detail=f"Invalid view type. Must be one of: {valid_views}")
        
        # Validate file type
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Save uploaded file
        file_path = await save_uploaded_file(file, session_id, view_type)
        
        # Store photo info
        session["photos"][view_type] = {
            "file_path": file_path,
            "original_filename": file.filename,
            "uploaded_at": datetime.utcnow(),
            "file_size": file.size if hasattr(file, 'size') else 0,
            "validation": None
        }
        
        # Update session status
        if len(session["photos"]) == 4:  # All photos uploaded
            session["status"] = "ready_for_processing"
        
        logger.info(f"Photo uploaded: {session_id}/{view_type}")
        
        return {
            "message": "Photo uploaded successfully",
            "view_type": view_type,
            "file_path": file_path,
            "photos_uploaded": len(session["photos"]),
            "photos_required": 4,
            "session_status": session["status"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Photo upload error: {e}")
        raise HTTPException(status_code=500, detail="Failed to upload photo")

@app.post("/api/v1/sessions/{session_id}/tape-measurements")
async def add_tape_measurement(
    session_id: str,
    tape_data: TapeMeasurement
):
    """Add manual tape measurement for improved accuracy"""
    try:
        # Validate session
        if session_id not in sessions_db:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions_db[session_id]
        
        # Validate measurement key
        valid_keys = ["bust_chest", "waist", "full_hip", "thigh", "bicep"]
        if tape_data.measurement_key not in valid_keys:
            raise HTTPException(status_code=400, detail=f"Invalid measurement key. Must be one of: {valid_keys}")
        
        # Store tape measurement
        session["tape_measurements"][tape_data.measurement_key] = {
            "value_cm": tape_data.value_cm,
            "photo_url": tape_data.photo_url,
            "added_at": datetime.utcnow()
        }
        
        logger.info(f"Tape measurement added: {session_id}/{tape_data.measurement_key}")
        
        return {
            "message": "Tape measurement added successfully",
            "measurement_key": tape_data.measurement_key,
            "value_cm": tape_data.value_cm
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Tape measurement error: {e}")
        raise HTTPException(status_code=500, detail="Failed to add tape measurement")

@app.post("/api/v1/sessions/{session_id}/process")
async def start_processing(
    session_id: str,
    background_tasks: BackgroundTasks
):
    """Start measurement processing job"""
    try:
        # Validate session
        if session_id not in sessions_db:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions_db[session_id]
        
        # Check if all photos are uploaded
        if len(session["photos"]) < 4:
            raise HTTPException(status_code=400, detail="All 4 photos required before processing")
        
        # Generate job ID
        job_id = f"job_{uuid.uuid4().hex[:12]}"
        
        # Create processing job
        processing_jobs[job_id] = {
            "job_id": job_id,
            "session_id": session_id,
            "status": "pending",
            "progress_percentage": 0,
            "current_step": "Initializing processing",
            "created_at": datetime.utcnow(),
            "estimated_completion": datetime.utcnow() + timedelta(seconds=45),
            "result": None
        }
        
        # Start background processing
        background_tasks.add_task(process_measurements_background, job_id, session_id)
        
        # Update session status
        session["status"] = "processing"
        session["processing_job_id"] = job_id
        
        return {
            "job_id": job_id,
            "message": "Processing started",
            "estimated_completion": processing_jobs[job_id]["estimated_completion"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Processing start error: {e}")
        raise HTTPException(status_code=500, detail="Failed to start processing")

async def process_measurements_background(job_id: str, session_id: str):
    """Background task for measurement processing"""
    try:
        job = processing_jobs[job_id]
        session = sessions_db[session_id]
        
        # Update job status
        job["status"] = "processing"
        job["current_step"] = "Loading images"
        job["progress_percentage"] = 10
        
        # Prepare image paths
        image_paths = {}
        for view_type, photo_info in session["photos"].items():
            image_paths[view_type] = photo_info["file_path"]
        
        job["current_step"] = "Detecting pose landmarks"
        job["progress_percentage"] = 30
        
        # Process with hybrid processor
        processor: HybridMeasurementProcessor = app.state.processor
        
        # Convert tape measurements to simple dict
        tape_measurements = {}
        for key, data in session["tape_measurements"].items():
            tape_measurements[key] = data["value_cm"]
        
        job["current_step"] = "Extracting measurements"
        job["progress_percentage"] = 60
        
        # Process measurements
        result = await processor.process_measurement_session(
            image_paths=image_paths,
            height_cm=session["height_cm"],
            processing_mode=session["processing_mode"],
            tape_measurements=tape_measurements if tape_measurements else None
        )
        
        job["current_step"] = "Finalizing results"
        job["progress_percentage"] = 90
        
        # Store results
        session["measurements"] = result.measurements
        session["confidence_scores"] = result.confidence_scores
        session["validation_result"] = result.validation.__dict__
        session["processing_cost"] = result.cost_naira
        session["processed_at"] = datetime.utcnow()
        session["status"] = "completed"
        
        # Complete job
        job["status"] = "completed"
        job["progress_percentage"] = 100
        job["current_step"] = "Processing completed"
        job["result"] = result
        
        logger.info(f"Processing completed: {session_id}, cost: ₦{result.cost_naira}")
        
    except Exception as e:
        logger.error(f"Background processing error: {e}")
        job["status"] = "failed"
        job["current_step"] = f"Error: {str(e)}"
        session["status"] = "failed"

@app.get("/api/v1/jobs/{job_id}", response_model=ProcessingStatus)
async def get_job_status(job_id: str):
    """Get processing job status"""
    if job_id not in processing_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = processing_jobs[job_id]
    
    return ProcessingStatus(
        job_id=job["job_id"],
        session_id=job["session_id"],
        status=job["status"],
        progress_percentage=job["progress_percentage"],
        current_step=job["current_step"],
        estimated_completion=job.get("estimated_completion"),
        result=job.get("result")
    )

@app.get("/api/v1/sessions/{session_id}/measurements")
async def get_measurements(session_id: str):
    """Get extracted measurements for session"""
    if session_id not in sessions_db:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions_db[session_id]
    
    if not session.get("measurements"):
        raise HTTPException(status_code=404, detail="Measurements not available")
    
    return {
        "session_id": session_id,
        "measurements": session["measurements"],
        "confidence_scores": session.get("confidence_scores", {}),
        "validation_result": session.get("validation_result", {}),
        "processing_cost": session.get("processing_cost", 0),
        "processed_at": session.get("processed_at"),
        "tape_measurements": session.get("tape_measurements", {})
    }

@app.post("/api/v1/sessions/{session_id}/export")
async def export_measurements(
    session_id: str,
    format: Literal["csv", "excel", "json"] = "json"
):
    """Export measurements in various formats"""
    if session_id not in sessions_db:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions_db[session_id]
    
    if not session.get("measurements"):
        raise HTTPException(status_code=404, detail="Measurements not available")
    
    # For demo, return JSON format
    # In production, generate actual CSV/Excel files
    export_data = {
        "date": datetime.utcnow().strftime("%d-%m-%Y"),
        "client_name": session["client_name"],
        "phone": session["phone"],
        "email": session.get("email", ""),
        "location": session.get("location", ""),
        "garment_type": session["garment_type"],
        "units": "cm",
        **session["measurements"]
    }
    
    return {
        "format": format,
        "data": export_data,
        "export_url": f"/api/v1/exports/{session_id}.{format}",
        "generated_at": datetime.utcnow()
    }

@app.get("/api/v1/stats")
async def get_statistics(current_user: dict = Depends(get_current_user)):
    """Get processing statistics"""
    total_sessions = len(sessions_db)
    completed_sessions = sum(1 for s in sessions_db.values() if s["status"] == "completed")
    total_cost = sum(s.get("processing_cost", 0) for s in sessions_db.values())
    
    # Calculate accuracy metrics (mock data for demo)
    avg_confidence = 0.87
    
    return {
        "total_sessions": total_sessions,
        "completed_sessions": completed_sessions,
        "success_rate": completed_sessions / max(total_sessions, 1) * 100,
        "total_processing_cost_naira": round(total_cost, 2),
        "average_confidence": avg_confidence,
        "average_processing_time_seconds": 32,
        "measurement_count": completed_sessions * 35 if completed_sessions > 0 else 0
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=9156,
        reload=True,
        log_level="info"
    )