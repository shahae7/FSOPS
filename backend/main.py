import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy import Boolean, Column, Integer, String, create_engine
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/todo_app",
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()


class TodoModel(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    done = Column(Boolean, default=False)


Base.metadata.create_all(bind=engine)


class TodoCreate(BaseModel):
    title: str


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {"message": "FastAPI Backend Running"}


@app.get("/api/todos")
def get_todos():
    with SessionLocal() as session:
        todos = session.query(TodoModel).order_by(TodoModel.id).all()
        return [{"id": todo.id, "title": todo.title, "done": todo.done} for todo in todos]


@app.post("/api/todos")
def add_todo(todo: TodoCreate):
    new_todo = TodoModel(title=todo.title, done=False)
    try:
        with SessionLocal() as session:
            session.add(new_todo)
            session.commit()
            session.refresh(new_todo)
            return {"id": new_todo.id, "title": new_todo.title, "done": new_todo.done}
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.delete("/api/todos/{todo_id}")
def delete_todo(todo_id: int):
    with SessionLocal() as session:
        todo = session.get(TodoModel, todo_id)
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        session.delete(todo)
        session.commit()
        return {"message": "Deleted", "id": todo_id}
