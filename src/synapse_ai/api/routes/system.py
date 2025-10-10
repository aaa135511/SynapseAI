# src/synapse_ai/api/routes/system.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def root():
    return {
        "status": "success",
        "message": "Welcome to SynapseAI API",
        "version": "0.1.0"
    }