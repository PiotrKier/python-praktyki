from fastapi import FastAPI
from pydantic import BaseModel

class Book(BaseModel):
    title: str
    author: str
    year: int

app = FastAPI()

books = [
    {"id": 1, "title": "The Hobbit", "author": "J.R.R. Tolkien", "year": 1937},
    {"id": 2, "title": "1984", "author": "George Orwell", "year": 1949},
    {"id": 3, "title": "Dune", "author": "Frank Herbert", "year": 1965},
    {"id": 4, "title": "Foundation", "author": "Isaac Asimov", "year": 1951},
    {"id": 5, "title": "Neuromancer", "author": "William Gibson", "year": 1984},
]

@app.get("/books")
def get_books():
    return books

@app.get("/books/{book_id}")
def get_book(book_id: int):
    for book in books:
        if book["id"] == book_id:
            return book

@app.post("/books")
def create_book(book: Book):
    new_id = max([b["id"] for b in books]) + 1 if books else 1
    book_data = book.model_dump()
    book_data["id"] = new_id
    books.append(book_data)
    return book_data

@app.put("/books/{book_id}")
def update_book(book_id: int, book: Book):
    for index, existing_book in enumerate(books):
        if existing_book["id"] == book_id:
            updated_book = book.model_dump()
            updated_book["id"] = book_id
            books[index] = updated_book
            return updated_book

@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    for index, book in enumerate(books):
        if book["id"] == book_id:
            removed_book = books.pop(index)
            return removed_book
