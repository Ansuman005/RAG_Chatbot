import uvicorn

if __name__ == "__main__":
    print("Starting RAG Chatbot server...")
    print("Try accessing:")
    print("1. http://localhost:4000")
    print("2. http://127.0.0.1:4000")
    
    uvicorn.run(
        "main:app",  # Back to main app
        host="0.0.0.0",
        port=4000,
        reload=True,
        log_level="info"
    )