from fastapi import APIRouter

router = APIRouter()

@router.get("/plans")
def read_plans():
    return [{"name": "Plan 1"}]
