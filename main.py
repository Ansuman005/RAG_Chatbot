from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from typing import List, Optional
import os
import logging
from dotenv import load_dotenv

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

app = FastAPI(title="RAG Chatbot with Google Docs Integration")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories if they don't exist
os.makedirs("static", exist_ok=True)
os.makedirs("templates", exist_ok=True)

try:
    # Mount static files
    app.mount("/static", StaticFiles(directory="static"), name="static")
    
    # Templates
    templates = Jinja2Templates(directory="templates")
except Exception as e:
    logger.error(f"Error setting up static files or templates: {e}")
    raise

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Error handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global error handler caught: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": str(exc)},
    )

# Root endpoint
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    try:
        return templates.TemplateResponse("index.html", {"request": request})
    except Exception as e:
        logger.error(f"Error rendering index template: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Include routers
try:
    from app.auth.router import auth_router
    from app.docs.router import docs_router
    from app.chat.router import chat_router

    app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
    app.include_router(docs_router, prefix="/docs", tags=["Google Docs"])
    app.include_router(chat_router, prefix="/chat", tags=["Chat"])
except Exception as e:
    logger.error(f"Error including routers: {e}")
    raise

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("APP_PORT", 3000))  # Changed default port to 3000
    host = os.getenv("APP_HOST", "localhost")
    logger.info(f"Starting server on {host}:{port}")
    uvicorn.run(
        "main:app", 
        host=host, 
        port=port, 
        reload=True, 
        log_level="debug",
        access_log=True
    )