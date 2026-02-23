from __future__ import annotations

from typing import List, Optional

from fastapi import FastAPI, Request, Response, Cookie, Form, HTTPException, UploadFile, File
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel, EmailStr, Field

app = FastAPI(title="Lab 8: FastAPI RESTful API")


# -----------------------------
# Класс User (задание про классы)
# -----------------------------
class User(BaseModel):
    id: int
    username: str
    email: EmailStr
    password: str  # В реальных проектах пароль хранят в хеше


# Имитация базы пользователей
USERS: List[User] = [
    User(id=1, username="ivan", email="ivan@example.com", password="12345"),
    User(id=2, username="olga", email="olga@example.com", password="qwerty"),
    User(id=3, username="petr", email="petr@example.com", password="pass123"),
]


# -----------------------------
# 1) Базовый API
# -----------------------------
@app.get("/")
def root():
    return {"message": "Hello, World!"}


# -----------------------------
# 2) Параметры
# -----------------------------
@app.get("/greet/{name}")
def greet(name: str):
    return {"message": f"Hello, {name}!"}


@app.get("/search")
def search(query: str):
    return {"message": f"You searched for: {query}"}


# -----------------------------
# 3) Разные типы ответов
# -----------------------------
@app.get("/json")
def about_me():
    return {
        "name": "Ваше имя",
        "age": 18,
        "hobbies": ["спорт", "музыка", "программирование"],
    }


@app.get("/file")
def send_file():
    # Создай файл data/example.txt
    return FileResponse("data/example.txt", media_type="text/plain", filename="example.txt")


@app.get("/redirect")
def redirect_to_root():
    return RedirectResponse(url="/")


# -----------------------------
# 4) Заголовки и куки
# -----------------------------
@app.get("/headers")
def get_headers(request: Request):
    return {"headers": dict(request.headers)}


@app.get("/set-cookie")
def set_cookie(response: Response):
    response.set_cookie(key="username", value="your_name", httponly=True)
    return {"message": "Cookie username установлена"}


@app.get("/get-cookie")
def get_cookie(username: Optional[str] = Cookie(default=None)):
    if username is None:
        return {"message": "Cookie username не найдена"}
    return {"username": username}


# -----------------------------
# 5) Данные запроса
# -----------------------------
@app.post("/login")
def login(username: str = Form(...), password: str = Form(...)):
    # Простейшая валидация (по желанию)
    if len(username) < 3:
        raise HTTPException(status_code=400, detail="username должен быть не короче 3 символов")
    if len(password) < 3:
        raise HTTPException(status_code=400, detail="password слишком короткий")
    return {"message": f"Welcome, {username}!"}


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    email: EmailStr
    password: str = Field(min_length=6)


@app.post("/register")
def register(data: RegisterRequest):
    if any(u.username == data.username for u in USERS):
        raise HTTPException(status_code=400, detail="Пользователь с таким username уже существует")

    new_id = max(u.id for u in USERS) + 1 if USERS else 1
    user = User(id=new_id, username=data.username, email=data.email, password=data.password)
    USERS.append(user)
    return {"message": f"User {data.username} registered successfully!", "id": new_id}


# -----------------------------
# 6) Работа с классами User
# -----------------------------
@app.get("/users")
def get_users():
    return USERS


@app.get("/users/{id}")
def get_user_by_id(id: int):
    for u in USERS:
        if u.id == id:
            return u
    raise HTTPException(status_code=404, detail="User not found")


# -----------------------------
# Доп. (по желанию): загрузка файла
# -----------------------------
@app.post("/upload")
def upload_file(file: UploadFile = File(...)):
    # Просто возвращаем имя файла, чтобы показать, что загрузка работает
    return {"filename": file.filename, "content_type": file.content_type}