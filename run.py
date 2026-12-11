import uvicorn

if __name__ == "__main__":
    # Start uvicorn server on port 8000, pointing to the FastAPI app in backend/app/main.py
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
