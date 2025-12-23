from datetime import timedelta, datetime
from typing import Optional

from fastapi import Depends, HTTPException, status, APIRouter
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from jose import jwt
from fastapi_limiter.depends import RateLimiter

from car_app.config import SECRET_KEY, ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS, ALGORITHM
from car_app.db.database import SessionLocal
from car_app.db.models import User, RefreshToken
from car_app.db.schema import UserCreateSchema

auth_router = APIRouter(prefix='/auth', tags=['Авторизация'])


# OAuth2 схема
oauth2_schema = OAuth2PasswordBearer(tokenUrl='/auth/login/')
password_context = CryptContext(schemes=['bcrypt'], deprecated='auto')


# DB сессия
async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Хэш кылуу / Текшерүү
def get_password_hash(password: str) -> str:
    # bcrypt 72 байттан узун пароль кабыл албайт
    return password_context.hash(password[:72])


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_context.verify(plain_password, hashed_password)


# JWT токендер
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({'exp': expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict):
    return create_access_token(data, expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS))


# -------------------- Endpoints --------------------

@auth_router.post('/register/', summary='Регистрация')
async def register(user: UserCreateSchema, db: Session = Depends(get_db)):
    # Текшерүү: username барбы
    existing_user = db.query(User).filter(User.username == user.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail='Username бар экен')

    # Пароль хэш
    hashed_password = get_password_hash(user.password)

    # Жаңы user түзүү
    new_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {'message': 'User successfully registered', 'user_id': new_user.id}


@auth_router.post('/login', dependencies=[Depends(RateLimiter(times=5, seconds=180))], summary='Авторизация')
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Маалымат туура эмес')

    access_token = create_access_token({'sub': str(user.id)})
    refresh_token = create_refresh_token({'sub': str(user.id)})

    token_entry = RefreshToken(token=refresh_token, user_id=user.id)
    db.add(token_entry)
    db.commit()

    return {'access_token': access_token, 'refresh_token': refresh_token, 'token_type': 'bearer'}


@auth_router.post('/logout', summary='Выход из системы')
async def logout(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not stored_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Маалымат туура эмес')

    db.delete(stored_token)
    db.commit()
    return {'message': 'Вы успешно вышли'}


@auth_router.post('/refresh/', summary='Рефреш токен')
async def refresh(refresh_token: str, db: Session = Depends(get_db)):
    token_entry = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not token_entry:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Маалымат туура эмес')

    access_token = create_access_token({'sub': str(token_entry.user_id)})
    return {'access_token': access_token, 'token_type': 'bearer'}


from jose import JWTError


def get_current_user(
    token: str = Depends(oauth2_schema),
    db: Session = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise credentials_exception

    return user
