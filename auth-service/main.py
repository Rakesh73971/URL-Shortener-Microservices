from fastapi import FastAPI, HTTPException
from redis_om import NotFoundError

from models import User
from schemas import RegisterSchema, LoginSchema
from security import hash_password, verify_password, create_access_token

app = FastAPI(title="Auth Service")


@app.post("/register")
def register(data: RegisterSchema):

    user = User.find(User.email == data.email).first()
    if user:
        raise HTTPException(status_code=400, detail="User already exists")

    new_user = User(
        email=data.email,
        password=hash_password(data.password)
    )
    new_user.save()

    return {"message": "User registered successfully"}


@app.post("/login")
def login(data: LoginSchema):

    user = User.find(User.email == data.email).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    if not verify_password(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(user.email)

    return {
        "access_token": token,
        "token_type": "bearer"
    }
