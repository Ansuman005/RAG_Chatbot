import sys
import traceback

print("Starting debug...")

try:
    print("1. Importing uvicorn...")
    import uvicorn
    print("✓ uvicorn imported successfully")
    
    print("2. Importing main app...")
    from main import app
    print("✓ main app imported successfully")
    
    print("3. Starting server...")
    uvicorn.run(
        app,  # Use the imported app directly
        host="0.0.0.0",
        port=4000,
        log_level="info"
    )
    
except Exception as e:
    print(f"❌ Error occurred: {e}")
    print("\nFull traceback:")
    traceback.print_exc()
    
    print("\nLet's try importing each module step by step...")
    
    try:
        print("Testing FastAPI...")
        from fastapi import FastAPI
        print("✓ FastAPI OK")
    except Exception as e:
        print(f"❌ FastAPI failed: {e}")
    
    try:
        print("Testing app.auth.router...")
        from app.auth.router import auth_router
        print("✓ auth_router OK")
    except Exception as e:
        print(f"❌ auth_router failed: {e}")
    
    try:
        print("Testing app.docs.router...")
        from app.docs.router import docs_router
        print("✓ docs_router OK")
    except Exception as e:
        print(f"❌ docs_router failed: {e}")
    
    try:
        print("Testing app.chat.router...")
        from app.chat.router import chat_router
        print("✓ chat_router OK")
    except Exception as e:
        print(f"❌ chat_router failed: {e}")
        traceback.print_exc()
