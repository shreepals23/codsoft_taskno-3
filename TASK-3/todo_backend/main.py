from fastapi import FastAPI

from database import Base, engine
from routes import router

Base.metadata.create_all(bind=engine)
app = FastAPI(title="To-Do List API")
app.include_router(router)
