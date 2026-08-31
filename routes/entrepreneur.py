from fastapi import APIRouter
from models.entrepreneur import Entrepreneur


router = APIRouter()


@router.post("/entrepreneur")
def entrepreneur(data: Entrepreneur):
    return {
        "message": "Entrepreneur data received",
        "data": data
    }