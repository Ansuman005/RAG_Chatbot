from langchain.chat_models import ChatOpenAI
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain.prompts import ChatPromptTemplate
from typing import List, Optional
import os

from .knowledge_base import KnowledgeBase
from .models import RAGResponse

class RAGEngine:
    def __init__(self, knowledge_base: KnowledgeBase):
        self.knowledge_base = knowledge_base
        
        # Initialize ChatOpenAI with gpt-4 model
        self.llm = ChatOpenAI(
            model="gpt-4",  # This will use GPT-4's most efficient version
            temperature=0.7,
            max_tokens=1000,
            streaming=True
        )
        
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )

        # Custom prompt template for better responses
        self.qa_template = ChatPromptTemplate.from_messages([
            ("system", """You are a helpful AI assistant with access to a knowledge base of documents. 
            When answering questions:
            1. If you find relevant information in the documents, use it to provide accurate answers
            2. Cite the specific documents you're drawing information from
            3. If you can't find relevant information, clearly state that and provide a general response
            4. Keep responses concise but informative"""),
            ("human", "{question}"),
            ("ai", "{answer}")
        ])
    
    async def generate_response(
        self,
        query: str,
        user
    ) -> RAGResponse:
        """Generate a response using RAG"""
        # Get relevant documents from knowledge base
        docs = await self.knowledge_base.search(query, user)
        
        if docs:
            # Create retrieval chain with documents
            chain = ConversationalRetrievalChain.from_llm(
                llm=self.llm,
                retriever=self.knowledge_base.get_retriever(user),
                memory=self.memory,
                return_source_documents=True,
                combine_docs_chain_kwargs={
                    "prompt": self.qa_template
                }
            )
            
            # Generate response
            response = chain({"question": query})
            
            return RAGResponse(
                text=response['answer'],
                source_documents=[{
                    'content': doc.page_content,
                    'metadata': doc.metadata
                } for doc in response.get('source_documents', [])],
                is_from_knowledge_base=True
            )
        else:
            # Fallback to general knowledge
            response = await self.llm.agenerate([[
                {"role": "system", "content": """You are a helpful AI assistant. 
                The user's question wasn't found in their documents, so provide a general response.
                Always mention that this is a general response not from their documents."""},
                {"role": "user", "content": query}
            ]])
            
            return RAGResponse(
                text=response.generations[0][0].text,
                source_documents=[],
                is_from_knowledge_base=False
            )