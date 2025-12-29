from pydantic import BaseModel

# Базова Pydantic-схема для спільних полів користувача.
# Використовується як батьківський клас для інших схем.
class UserBase(BaseModel):
    login: str
    name : str
    surname: str
    age: int


# Схема для створення нового користувача.
# Наслідує поля з `UserBase` та додає пароль.
class UserCreate(UserBase):
    # Пароль під час реєстрації/створення
    password: str


# Схема для повернення даних користувача клієнту/реакції API.
# Додає `id` та `role` до базових полів.
class UserRead(UserBase):
    # Унікальний ідентифікатор користувача з бази даних
    id: int
    # Роль користувача (наприклад: 'admin', 'user')
    role: str

    class Config:
        # Дозволяє працювати зі SQLAlchemy/ORM-моделями без конвертації у dict
        orm_mode = True


# Схема для JWT або іншого токена доступу.
class Token(BaseModel):
    # Сам токен доступу (зазвичай JWT)
    access_token: str
    # Тип токена, наприклад: 'bearer'
    token_type: str


# Додаткові дані, які можуть бути закодовані в токені (не обов'язково).
class TokenData(BaseModel):
    # Логін з токена (може бути відсутній)
    login: str | None = None
    # Роль з токена (може бути відсутня)
    role:  str | None = None
