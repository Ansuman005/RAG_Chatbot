# RAG-powered Chatbot with Google Docs Integration

This project implements a Retrieval-Augmented Generation (RAG) chatbot that integrates with Google Docs. Users can sign in with their Google account, select documents to add to the chatbot's knowledge base, and interact with the chatbot to get information from their documents.

## Features

- Google account authentication (OAuth 2.0)
- View and select Google Docs to add to knowledge base
- Natural language querying of document content
- RAG-based response generation
- Fallback to general knowledge when document content doesn't contain the answer
- Simple, interactive web interface

## Technical Stack

- Backend: Python with FastAPI
- Authentication: Google OAuth 2.0
- Vector Store: FAISS (Facebook AI Similarity Search)
- Embeddings: HuggingFace Sentence Transformers (all-MiniLM-L6-v2)
- LLM: GPT-4 (OpenAI)
- Frontend: HTML/JavaScript with Tailwind CSS

## Setup

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd codemate
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up Google OAuth 2.0:
   - Go to the Google Cloud Console
   - Create a new project
   - Enable the Google Docs API and Google Drive API
   - Create OAuth 2.0 credentials
   - Download the client secrets file and save it as `client_secrets.json` in the project root

5. Create a `.env` file with the following variables:
   ```
   OPENAI_API_KEY=your_openai_api_key
   SECRET_KEY=your_secret_key_for_jwt
   ```

6. Run the application:
   ```bash
   uvicorn main:app --reload
   ```

7. Open http://localhost:8000 in your browser

## Usage

1. Sign in with your Google account
2. Select the Google Docs you want to add to the chatbot's knowledge base
3. Start chatting! Ask questions about your documents
4. The chatbot will:
   - Search for relevant information in your documents
   - Generate responses based on the found content
   - Fall back to general knowledge if no relevant information is found

## Project Structure

```
codemate/
├── app/
│   ├── auth/           # Authentication handling
│   ├── chat/           # Chat and RAG implementation
│   └── docs/           # Google Docs integration
├── templates/          # HTML templates
├── static/            # Static files
├── main.py           # FastAPI application
├── requirements.txt  # Python dependencies
└── README.md        # This file
```

## API Endpoints

- `/auth/login`: Initiate Google OAuth login
- `/auth/callback`: OAuth callback handler
- `/docs/list`: List available Google Docs
- `/chat/add_document`: Add document to knowledge base
- `/chat/chat`: Send/receive chat messages
- `/chat/documents`: List documents in knowledge base

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.
