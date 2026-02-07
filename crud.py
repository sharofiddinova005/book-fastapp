# crud.py
from sqlalchemy.orm import Session
from sqlalchemy import or_

import models
from models import Book
from schemas import BookCreate

from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta
from models import User
from schemas import UserLogin

# --- Basic CRUD ---
def create_book(db: Session, book: BookCreate):
    new_book = Book(**book.dict())
    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

def get_books(db: Session):
    return db.query(Book).all()

def get_book(db: Session, book_id: int):
    return db.query(Book).filter(Book.id == book_id).first()

def update_book(db: Session, book_id: int, book: BookCreate):
    db_book = get_book(db, book_id)
    if not db_book:
        return None
    for key, value in book.dict().items():
        setattr(db_book, key, value)
    db.commit()
    db.refresh(db_book)
    return db_book

def delete_book(db: Session, book_id: int):
    book = get_book(db, book_id)
    if not book:
        return None
    db.delete(book)
    db.commit()
    return book

# --- Pagination ---
def get_books_pagination(db: Session, skip: int = 0, limit: int = 10):
    return db.query(Book).offset(skip).limit(limit).all()

# --- Search ---
def search_books(db: Session, q: str):
    return db.query(Book).filter(
        or_(
            Book.title.ilike(f"%{q}%"),
            Book.author.ilike(f"%{q}%"),
            Book.color.ilike(f"%{q}%")
        )
    ).all()

# --- Partial Update ---
def partial_update_book(db: Session, book_id: int, fields: dict):
    db_book = get_book(db, book_id)
    if not db_book:
        return None
    for key, value in fields.items():
        setattr(db_book, key, value)
    db.commit()
    db.refresh(db_book)
    return db_book


# --- Security ---
SECRET_KEY = "SECRET_KEY_123"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    return pwd_context.hash(password)

def verify_password(password: str, hashed_password: str):
    return pwd_context.verify(password, hashed_password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# --- User CRUD ---
def create_user(db: Session, username: str, email: str, password: str):
    hashed_password = pwd_context.hash(password)
    new_user = models.User(username=username, email=email, password=hashed_password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def authenticate_user(db, username: str, password: str):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user

