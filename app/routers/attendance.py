from fastapi import APIRouter

router = APIRouter()

@router.get("/attendance")
def read_attendance():
    return [{"name": "Attendance 1"}]
