# from fastapi import FastAPI, Query
# from pydantic import BaseModel
# from typing import Union

# app = FastAPI(title="kasenkov")

# #Валідація - перевірка даних на відповідність певним вимогам
# #Фільтрація - відсіювання непотрібних даних

# class Product(BaseModel):
#     name: str
#     price: float

# @app.post("/add-product")
# def add_product(product: Product):
#     return product

# # @app.get("/products")
# # def show_products( type: str, id: int =  0):
# #     return [{"type": type, "id": id}]

# # @app.get("/products")
# # def show_products(id: Union[int, None] = None):
# #     return [{"id": id}]

# @app.get("/products/")
# def show_products(int =  Query):
#     return [{"type": type, "id": id}]



from fastapi import FastAPI
from fastapi.templating import Jinja2Templates
from starlette.requests import Request
app = FastAPI()
# Вказуємо шаблони Jinja2
templates = Jinja2Templates(directory="templates")
# Головна сторінка
@app.get("/")
def read_root(request: Request):
 # Дані, які будуть передані в шаблон
    data = {"message": "Hello, World!"}

 # Відображення сторінки з використанням Jinja2
    return templates.TemplateResponse("index.html", {"request": request, "data": data})