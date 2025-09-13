from langchain.vectorstores import FAISS
from langchain.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
from typing import List, Optional
import os
import faiss
import numpy as np
import pickle

from app.docs.router import get_docs_service

class KnowledgeBase:
    def __init__(self):
        # Don't initialize embeddings in __init__ to avoid segfault
        self._embeddings = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )
        self.vector_stores = {}  # User-specific vector stores
        self.index_path = "./data/faiss"
        os.makedirs(self.index_path, exist_ok=True)
    
    @property
    def embeddings(self):
        """Lazy loading of embeddings to avoid segfault during import"""
        if self._embeddings is None:
            self._embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2"
            )
        return self._embeddings
    
    def _get_store_path(self, user_email: str) -> str:
        """Get path for user's FAISS index and documents"""
        return os.path.join(self.index_path, user_email)
    
    def _get_user_store(self, user) -> FAISS:
        """Get or create user-specific vector store"""
        if user.email not in self.vector_stores:
            store_path = self._get_store_path(user.email)
            
            # Try to load existing index
            if os.path.exists(os.path.join(store_path, "index.faiss")):
                self.vector_stores[user.email] = FAISS.load_local(
                    store_path,
                    self.embeddings
                )
            else:
                # Create new empty index
                self.vector_stores[user.email] = FAISS.from_texts(
                    ["placeholder"],  # Need at least one document to initialize
                    self.embeddings
                )
                # Save the index
                os.makedirs(store_path, exist_ok=True)
                self.vector_stores[user.email].save_local(store_path)
                
        return self.vector_stores[user.email]
    
    async def add_document(self, doc_id: str, user) -> None:
        """Add a document to the knowledge base"""
        # Get document content
        docs_service = get_docs_service(user)
        document = docs_service.documents().get(documentId=doc_id).execute()
        
        # Extract and split text
        text = self._extract_text(document)
        docs = self.text_splitter.create_documents(
            [text],
            metadatas=[{"source": doc_id, "title": document.get("title", "")}]
        )
        
        # Add to vector store
        vector_store = self._get_user_store(user)
        vector_store.add_documents(docs)
        
        # Save updated index
        store_path = self._get_store_path(user.email)
        vector_store.save_local(store_path)
    
    async def search(
        self,
        query: str,
        user,
        k: int = 4
    ) -> List[Document]:
        """Search for relevant documents"""
        vector_store = self._get_user_store(user)
        return vector_store.similarity_search(query, k=k)
    
    def get_retriever(self, user):
        """Get retriever for RAG"""
        vector_store = self._get_user_store(user)
        return vector_store.as_retriever(
            search_kwargs={"k": 4}
        )
    
    async def list_documents(self, user) -> List[str]:
        """List documents in the knowledge base"""
        vector_store = self._get_user_store(user)
        docs = vector_store.similarity_search("", k=1000)  # Get all docs
        unique_docs = {
            doc.metadata.get("source"): doc.metadata.get("title")
            for doc in docs if doc.metadata.get("source")
        }
        return list(unique_docs.keys())
    
    def _extract_text(self, document) -> str:
        """Extract text from Google Doc"""
        text = []
        for element in document.get('body', {}).get('content', []):
            if 'paragraph' in element:
                for para_element in element['paragraph']['elements']:
                    if 'textRun' in para_element:
                        text.append(para_element['textRun']['content'])
        return ''.join(text)