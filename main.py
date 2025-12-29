from fastapi import FastAPI, Depends, HTTPException, Form  # Імпортує FastAPI, Depends для залежностей, HTTPException для помилок і Form для обробки форм
from fastapi.responses import HTMLResponse  # Імпортує HTMLResponse для повернення HTML-відповідей
from fastapi.security import OAuth2PasswordRequestForm  # Імпортує схему форми OAuth2 для отримання username/password
from sqlalchemy.orm import Session  # Імпортує Session для типізації об'єкта сесії SQLAlchemy
from db import models, shemas, crud  # Імпортує модулі models, shemas і crud з пакету db
from db.database import SessionLocal, engine, Base  # Імпортує SessionLocal, engine і Base для роботи з БД
from db.security import *  # Імпортує утиліти безпеки (наприклад, create_token, get_current_user)
from fastapi.templating import Jinja2Templates  # Імпортує Jinja2Templates для рендерингу шаблонів
from fastapi import Request  # Імпортує Request для доступу до даних запиту в обробниках
from fastapi.responses import RedirectResponse  # Імпортує RedirectResponse для здійснення редиректів

Base.metadata.create_all(bind = engine)  # Створює таблиці в базі даних згідно з моделями, якщо їх ще немає

app = FastAPI()  # Ініціалізує екземпляр FastAPI
templates = Jinja2Templates(directory="templates")  # Налаштовує Jinja2 на папку з шаблонами

def get_db():  # Генератор-залежність для отримання сесії бази даних
    db = SessionLocal()  # Відкриває нову сесію бази даних
    try:
        yield db  # Повертає сесію обробнику маршруту
    finally:
        db.close()  # Закриває сесію після використання

@app.get("/", response_class=HTMLResponse)  # Маршрут GET '/' повертає HTML-сторінку
def root(request: Request):  # Обробник кореневого маршруту приймає об'єкт Request
    return templates.TemplateResponse(  # Повертає відрендерений шаблон index.html
        "index.html",
        {"request": request}
    )

@app.get("/login", response_class=HTMLResponse)  # Маршрут GET '/login' повертає форму логіну
def login_form(request: Request):  # Обробник форми логіну приймає Request
    return templates.TemplateResponse(  # Повертає шаблон login.html та відсутність помилки
        "login.html",
        {"request": request, "error": None}
    )

@app.post("/login", response_class = HTMLResponse)  # Маршрут POST '/login' обробляє авторизацію через веб-форму
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db:Session = Depends(get_db), request: Request = None):  # Обробник логіну: отримує дані форми та сесію БД
    user = crud.get_user_by_credentials(db, form_data.username, form_data.password)  # Перевіряє логін і пароль через CRUD
    if not user:
        return templates.TemplateResponse(  # Якщо автентифікація невдала — показує сторінку логіну з помилкою
        "login.html",
        {"request": request, "error": "Неправильний логін або пароль"}
    )
    access_token = create_token(data = {"sub": user.login, "role": user.role})  # Створює JWT-токен з інформацією про користувача
    response = RedirectResponse(url = "/", status_code=303)  # Готує редирект на головну сторінку
    response.set_cookie(key = "access_token", value = access_token)  # Встановлює cookie з токеном доступу
    return response  # Повертає редирект у відповідь

@app.post("/token", response_model=shemas.Token)  # API-ендпоінт для отримання токена (повертає JSON з токеном)
def login_for_api_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):  # Обробник логіну для API
    user = crud.get_user_by_credentials(db, form_data.username, form_data.password)  # Аутентифікує користувача
    if not user:
        raise HTTPException(  # Якщо автентифікація не вдалася — піднімає HTTP 401
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неправильний логін або пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token = create_token(data={"sub": user.login, "role": user.role})  # Створює JWT для API-доступу
    return {"access_token": access_token, "token_type": "bearer"}  # Повертає JSON з токеном

@app.post("/user/add/", response_model=shemas.UserRead)  # Ендпоінт для створення нового користувача
def add_user(user: shemas.UserCreate, db: Session = Depends(get_db), current_user: shemas.TokenData = Depends(get_current_user)):  # Обробник створення користувача, вимагає аутентифікацію
    existing = crud.get_user_by_login(db, user.login)  # Перевіряє, чи існує користувач з таким логіном
    if existing:
        raise HTTPException(status_code=400, detail= "user already exists")  # Якщо існує — повертає помилку 400
    db_user = crud.create_user(db, user)  # Створює нового користувача через CRUD
    return db_user  # Повертає створений об'єкт користувача

@app.put("/user/edit/{login}", response_model=shemas.UserRead)  # Ендпоінт для редагування профілю користувача
def edit_user(login: str, user: shemas.UserCreate, db: Session = Depends(get_db), current_user: shemas.TokenData = Depends(get_current_user)):  # Обробник оновлення даних користувача
    if current_user.login != login and current_user.role != "admin":  # Перевіряє, чи користувач має право редагувати (свій акаунт або адмін)
        raise HTTPException(status_code=403, detail = "Not enough permissions")  # Якщо немає прав — повертає 403
    db_user = crud.update_user(db, login, user)  # Оновлює дані користувача через CRUD
    if not db_user:
        return HTTPException(status_code=400, detail= "user is not exists")  # Якщо користувача не знайдено — повертає помилку (краще raise)
    return db_user  # Повертає оновлений об'єкт користувача
    

@app.delete("/user/delete/{login}")  # Ендпоінт для видалення користувача за логіном
def delete_user(login: str, db: Session = Depends(get_db), current_user: shemas.TokenData = Depends(get_current_admin)):  # Обробник видалення, вимагає права адміністратора
    ok = crud.delete_user(db, login)  # Виконує видалення через CRUD і повертає булевий результат
    if not ok:
        raise HTTPException(status_code=404, detail="User not found")  # Якщо користувача не знайдено — повертає 404
    return {"message": "User deleted"}  # Повертає повідомлення про успішне видалення
