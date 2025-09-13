from fastapi import APIRouter, Depends, HTTPException
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from typing import List, Optional
import json

from app.auth.dependencies import get_current_user
from app.auth.models import User
from .models import Document, DocumentContent
from .utils import extract_text_from_doc

docs_router = APIRouter()

def get_docs_service(user: User):
    """Create Google Docs API service instance"""
    creds_dict = json.loads(user.credentials)
    credentials = Credentials(
        token=creds_dict['token'],
        refresh_token=creds_dict['refresh_token'],
        token_uri=creds_dict['token_uri'],
        client_id=creds_dict['client_id'],
        client_secret=creds_dict['client_secret'],
        scopes=creds_dict['scopes']
    )
    return build('docs', 'v1', credentials=credentials)

def get_drive_service(user: User):
    """Create Google Drive API service instance"""
    creds_dict = json.loads(user.credentials)
    credentials = Credentials(
        token=creds_dict['token'],
        refresh_token=creds_dict['refresh_token'],
        token_uri=creds_dict['token_uri'],
        client_id=creds_dict['client_id'],
        client_secret=creds_dict['client_secret'],
        scopes=creds_dict['scopes']
    )
    return build('drive', 'v3', credentials=credentials)

@docs_router.get("/list", response_model=List[Document])
async def list_documents(current_user: User = Depends(get_current_user)):
    """List all Google Docs in the user's Drive"""
    drive_service = get_drive_service(current_user)
    
    # Search for Google Docs files
    results = drive_service.files().list(
        q="mimeType='application/vnd.google-apps.document'",
        fields="files(id, name, modifiedTime)"
    ).execute()
    
    documents = []
    for item in results.get('files', []):
        documents.append(Document(
            id=item['id'],
            name=item['name'],
            modified_time=item['modifiedTime']
        ))
    
    return documents

@docs_router.get("/{doc_id}/content", response_model=DocumentContent)
async def get_document_content(
    doc_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get the content of a specific Google Doc"""
    docs_service = get_docs_service(current_user)
    
    try:
        # Get the document content
        document = docs_service.documents().get(documentId=doc_id).execute()
        
        # Extract text content
        content = extract_text_from_doc(document)
        
        return DocumentContent(
            id=doc_id,
            name=document.get('title', ''),
            content=content
        )
    except Exception as e:
        raise HTTPException(
            status_code=404,
            detail=f"Document not found or access denied: {str(e)}"
        )
