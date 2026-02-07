from pydantic import BaseModel, EmailStr
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, EmailStr

class BookCreate(BaseModel):
    title: str
    author: str
    desc: Optional[str] = None
    price: Decimal
    color: Optional[str] = None

class BookResponse(BookCreate):
    id: int

    class Config:
        orm_mode = True

class BookResponseMessage(BaseModel):
    msg:str
    book: BookResponse
    status: int

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    desc: Optional[str] = None
    price: Optional[Decimal] = None
    color: Optional[str] = None


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str



class UserLogin(BaseModel):
    username:str
    password:str


class UserResponse(BaseModel):
    id: int
    username: str
    # email: EmailStr

    class Config:
        orm_mode = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


