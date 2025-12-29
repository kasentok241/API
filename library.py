from fastapi import FastAPI, HTTPException
from fastapi.templating import Jinja2Templates
from starlette.requests import Request
from pydantic import BaseModel, Field

app = FastAPI()

library = {}

class Book(BaseModel):
    title: str = Field(min_length=1, max_length=100) # "Воно"
    author: str = Field(min_length=1, max_length=50)
    pages: int = Field(ge = 10) # 

"""
library = {
    "Стівен Кінг": [{"Воно", 500}, {"Сяйво", 600}]
}
"""
@app.post("/book/add/")
def add_book(book: Book):
    if book.author not in library:
        library[book.author] = []
    for b in library[book.author]:
        if b["title"] == book.title:
            raise HTTPException(status_code=400, detail = "Book already exists")
    
    library[book.author].append({"title":book.title, "pages": book.pages})
    print(library)
    return {"message": "Book added", "book": book}