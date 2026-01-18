from passlib.context import CryptContext
from datetime import datetime,timedelta
import jwt

SECRET_KEY = "SECRET123"
ALGORITHM = "HS256"
TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=['bcrypt'],deprecated='auto')

def hash_password(password:str):
    return pwd_context.hash(password)

def verify_password(password:str,hashed:str):
    return pwd_context.verify(password,hashed)

def create_access_token(email:str):
    payload = {
        "sub": email,
        "exp": datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    }
    return jwt.encode(payload,SECRET_KEY,algorithm=ALGORITHM)
