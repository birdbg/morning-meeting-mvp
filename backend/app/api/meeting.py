
from fastapi import APIRouter

router = APIRouter(prefix="/api/meeting", tags=["meeting"])

@router.post("/generate")
def generate_meeting():

    return {
        "meeting_id": 1,
        "status": "success"
    }

@router.get("/{meeting_id}")
def get_meeting(meeting_id: int):

    return {
        "meeting_id": meeting_id,
        "title": "制造管控中心早会"
    }
