from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
import os

from app.auth.dependencies import get_current_user
from app.auth.models import User
from .models import ChatMessage, ChatResponse
from .rag_engine import RAGEngine
from .knowledge_base import KnowledgeBase

chat_router = APIRouter()

# Initialize these lazily to avoid segfault during import
_knowledge_base = None
_rag_engine = None

def get_knowledge_base():
    global _knowledge_base
    if _knowledge_base is None:
        _knowledge_base = KnowledgeBase()
    return _knowledge_base

def get_rag_engine():
    global _rag_engine
    if _rag_engine is None:
        _rag_engine = RAGEngine(get_knowledge_base())
    return _rag_engine

@chat_router.post("/add_document")
async def add_document(
    doc_id: str,
    current_user: User = Depends(get_current_user)
):
    """Add a document to the knowledge base"""
    try:
        knowledge_base = get_knowledge_base()
        await knowledge_base.add_document(doc_id, current_user)
        return {"message": "Document added successfully"}
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to add document: {str(e)}"
        )

@chat_router.post("/chat", response_model=ChatResponse)
async def chat(
    message: ChatMessage,
    current_user: User = Depends(get_current_user)
):
    """Process a chat message using RAG"""
    try:
        # Get response from RAG engine
        rag_engine = get_rag_engine()
        response = await rag_engine.generate_response(
            message.text,
            current_user
        )
        
        return ChatResponse(
            response=response.text,
            source_documents=response.source_documents,
            is_from_knowledge_base=response.is_from_knowledge_base
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate response: {str(e)}"
        )

@chat_router.get("/documents", response_model=List[str])
async def list_knowledge_base_documents(
    current_user: User = Depends(get_current_user)
):
    """List documents in the knowledge base"""
    knowledge_base = get_knowledge_base()
    return await knowledge_base.list_documents(current_user)