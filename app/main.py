from fastapi import FastAPI

from app.routers.users import router as users_router


app = FastAPI(
    title="FastAPI CRUD",
    description="API RESTful desenvolvida com FastAPI, SQLAlchemy e PostgreSQL",
    version="1.0.0"
)


app.include_router(users_router)