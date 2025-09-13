from pydantic import BaseModel
from typing import List, Optional, Dict

class ChatMessage(BaseModel):
    text: str

class DocumentReference(BaseModel):
    content: str
    metadata: Dict

class RAGResponse(BaseModel):
    text: str
    source_documents: List[DocumentReference]
    is_from_knowledge_base: bool

class ChatResponse(BaseModel):
    response: str
    source_documents: List[DocumentReference]
    is_from_knowledge_base: bool