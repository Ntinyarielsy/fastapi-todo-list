from datetime import timedelta
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from .auth import create_access_token
from .security import ACCESS_TOKEN_EXPIRE_MINUTES
from .settings import settings

router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)

@router.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    if form.username != settings.TEST_USERNAME or form.password != settings.TEST_PASSWORD:
        return {"error": "invalid credentials"}

    token = create_access_token(
        data={"sub": form.username}, 
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {"access_token": token, "token_type": "bearer"}