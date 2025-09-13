from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

@app.get("/ping")
def ping():
    return {"status": "ok"}

if __name__ == "__main__":
    print("Starting server...")
    print("Try accessing:")
    print("1. http://localhost:4000")
    print("2. http://127.0.0.1:4000")
    print("3. http://0.0.0.0:4000")
    uvicorn.run(
        app, 
        host="0.0.0.0",  # Binding to all interfaces
        port=4000,       # Using port 4000
        log_level="info"
    )