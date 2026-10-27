from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from api.db.db import create_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db()
    yield


app = FastAPI(title="KPKServiceAPI", description="API для КПК Сервис. Курсовой проект", lifespan=lifespan, openapi_url="/api")



app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "API strated"}

def main():
    uvicorn.run("main:app", port=8000)

if __name__ == "__main__":
    main()