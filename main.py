# main.py
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List
from jose import jwt, JWTError

import models, schemas, crud
from database import SessionLocal, engine

app = FastAPI(title="Book API")

# --- Database yaratish ---
models.Base.metadata.create_all(bind=engine)


# --- DB Session ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# --- OAuth2 ---
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


# --- Current user ---
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(token, crud.SECRET_KEY, algorithms=[crud.ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user


# --- Signup ---
@app.post("/signup", response_model=schemas.UserResponse)
def signup(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # Foydalanuvchi borligini tekshirish
    existing_user = db.query(models.User).filter(
        (models.User.username == user.username) | (models.User.email == user.email)
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")

    # Yangi foydalanuvchi yaratish
    new_user = crud.create_user(db, user.username, user.email, user.password)
    return new_user


# --- Login ---
@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    access_token = crud.create_access_token({"sub": user.id})
    return {"access_token": access_token, "token_type": "bearer"}


# --- Books CRUD (JWT himoyalangan) ---
@app.post("/books", response_model=schemas.BookResponseMessage)
def create_book(
        book: schemas.BookCreate,
        db: Session = Depends(get_db),
        current_user: schemas.UserResponse = Depends(get_current_user)
):
    book_obj = crud.create_book(db, book)
    return {"msg": "Kitob qo'shildi", "book": book_obj, "status": 201}


@app.get("/books", response_model=List[schemas.BookResponse])
def read_books(
        db: Session = Depends(get_db),
        current_user: schemas.UserResponse = Depends(get_current_user)
):
    return crud.get_books(db)


@app.get("/books/{book_id}", response_model=schemas.BookResponse)
def read_book(
        book_id: int,
        db: Session = Depends(get_db),
        current_user: schemas.UserResponse = Depends(get_current_user)
):
    book = crud.get_book(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.put("/books/{book_id}", response_model=schemas.BookResponse)
def update_book(
        book_id: int,
        book: schemas.BookCreate,
        db: Session = Depends(get_db),
        current_user: schemas.UserResponse = Depends(get_current_user)
):
    updated = crud.update_book(db, book_id, book)
    if not updated:
        raise HTTPException(status_code=404, detail="Book not found")
    return updated


@app.patch("/books/{book_id}", response_model=schemas.BookResponse)
def partial_update_book(
        book_id: int,
        book: schemas.BookUpdate,
        db: Session = Depends(get_db),
        current_user: schemas.UserResponse = Depends(get_current_user)
):
    updated = crud.partial_update_book(db, book_id, book.dict(exclude_unset=True))
    if not updated:
        raise HTTPException(status_code=404, detail="Book not found")
    return updated


@app.delete("/books/{book_id}")
def delete_book(
        book_id: int,
        db: Session = Depends(get_db),
        current_user: schemas.UserResponse = Depends(get_current_user)
):
    deleted = crud.delete_book(db, book_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Book not found")
    return {"message": "Book deleted"}


# --- Pagination ---
@app.get("/books-pagination", response_model=List[schemas.BookResponse])
def read_books_pagination(
        page: int = 1,
        limit: int = 10,
        db: Session = Depends(get_db),
        current_user: schemas.UserResponse = Depends(get_current_user)
):
    skip = (page - 1) * limit
    return crud.get_books_pagination(db, skip=skip, limit=limit)


# --- Search ---
@app.get("/books/search", response_model=List[schemas.BookResponse])
def search_books(
        q: str,
        db: Session = Depends(get_db),
        current_user: schemas.UserResponse = Depends(get_current_user)
):
    return crud.search_books(db, q)
