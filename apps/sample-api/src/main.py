from fastapi import FastAPI
from fastapi.responses import JSONResponse
import uvicorn
import os
from datetime import datetime

app = FastAPI(title="Selar Sample API", version="1.0.0")

@app.get("/")
async def root():
    return {"message": "Welcome to Selar Sample API", "timestamp": datetime.utcnow()}

@app.get("/health")
async def health_check():
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "service": "selar-sample-api",
            "version": "1.0.0",
            "timestamp": datetime.utcnow().isoformat(),
            "environment": os.getenv("ENVIRONMENT", "development")
        }
    )

@app.get("/api/v1/users")
async def get_users():
    return {
        "users": [
            {"id": 1, "name": "John Doe", "email": "john@selar.co"},
            {"id": 2, "name": "Jane Smith", "email": "jane@selar.co"}
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=int(os.getenv("PORT", 8000)))