import fastapi
import uvicorn
import redis.asyncio as redis
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi_limiter import FastAPILimiter
from starlette.middleware.sessions import SessionMiddleware

from car_app.admin.setup import setup_admin
from car_app.db.database import SessionLocal
from car_app.api.endpoints import auth, predict, users





async def init_redis():
    return redis.Redis.from_url("redis://localhost", encoding='utf-8', decode_responses=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    redis = await init_redis()
    await FastAPILimiter.init(redis)
    yield
    await redis.aclose()


async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

pdd_app = fastapi.FastAPI(title='Traffic Signs + AI Model', lifespan=lifespan)
pdd_app.add_middleware(SessionMiddleware, secret_key='SECRET_KEY')
setup_admin(pdd_app)


pdd_app.include_router(users.router)
pdd_app.include_router(auth.auth_router)
pdd_app.include_router(predict.router, prefix="/ai", tags=["AI"])


if __name__ == '__main__':
    uvicorn.run(pdd_app, host='127.0.0.1', port=8080)
