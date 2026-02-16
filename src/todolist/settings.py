import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from pydantic import SecretStr

load_dotenv()

class Settings(BaseSettings):
    SECRET_KEY: SecretStr
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    DATABASE_URL: str

    # dev/test user
    TEST_USERNAME: str
    TEST_PASSWORD: str

settings = Settings()
