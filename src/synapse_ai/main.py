# src/synapse_ai/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api.routes import system  # 导入新的路由模块

app = FastAPI(
    title="SynapseAI",
    description="AI-powered API service platform",
    version="0.1.0"
)

# CORS middleware configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Modify this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(system.router, tags=["System"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
