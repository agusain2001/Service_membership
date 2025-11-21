from fastapi import APIRouter

router = APIRouter()

@router.get("/subscriptions")
def read_subscriptions():
    return [{"name": "Subscription 1"}]
