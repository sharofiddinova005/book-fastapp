from mmap import ACCESS_COPY

from jose.constants import ALGORITHMS
from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt
from typing_extensions import deprecated

SECRET_KEY = "SECRET_KEY_123"
ALGORITHMS = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


def create_access_token(data:dict):
    to_encode =data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHMS)


pwd_context = CryptContext(schemas=["bcrypt"], deprecated="auto")


def hash_password(password: str):
    return pwd_context.hash(password)


def verify_password(password, hashed_password):
    return pwd_context.verify(password, hashed_password)
