from fastapi import APIRouter

router = APIRouter()

@router.get("/members")
def read_members():
    return [{"name": "Member 1"}]
