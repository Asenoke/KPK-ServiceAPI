from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from api.db.db import create_db
from api.auth.routers import router as auth_router
from api.print_requests.routers import router as print_requests_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_db()
    yield


app = FastAPI(title="KPKServiceAPI", description="API для КПК Сервис. Курсовой проект", lifespan=lifespan, openapi_url="/api")

app.include_router(auth_router)
app.include_router(print_requests_router)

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