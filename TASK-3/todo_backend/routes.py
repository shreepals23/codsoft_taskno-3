from typing import List, Optional

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import controllers as c
from database import get_db
from models import Priority, StatusIn, TaskIn, TaskOut, TaskUpdate, User, UserIn

router = APIRouter()


@router.post("/auth/register", status_code=201)
def register(data: UserIn, db: Session = Depends(get_db)):
    return c.register(db, data)


@router.post("/auth/login")
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    return c.login(db, form.username, form.password)


@router.post("/tasks", response_model=TaskOut, status_code=201)
def create(data: TaskIn, db: Session = Depends(get_db), user: User = Depends(c.current_user)):
    return c.create_task(db, user, data)


@router.get("/tasks", response_model=List[TaskOut])
def list_all(completed: Optional[bool] = None, search: Optional[str] = None,
             priority: Optional[Priority] = None, category: Optional[str] = None,
             db: Session = Depends(get_db), user: User = Depends(c.current_user)):
    return c.list_tasks(db, user, completed, search, priority, category)


@router.get("/tasks/{task_id}", response_model=TaskOut)
def get_one(task_id: int, db: Session = Depends(get_db), user: User = Depends(c.current_user)):
    return c.get_task(db, user, task_id)


@router.put("/tasks/{task_id}", response_model=TaskOut)
def update(task_id: int, data: TaskUpdate, db: Session = Depends(get_db),
           user: User = Depends(c.current_user)):
    return c.update_task(db, user, task_id, data)


@router.patch("/tasks/{task_id}/status", response_model=TaskOut)
def set_status(task_id: int, data: StatusIn, db: Session = Depends(get_db),
               user: User = Depends(c.current_user)):
    return c.update_task(db, user, task_id, data)


@router.delete("/tasks/{task_id}", status_code=204)
def delete(task_id: int, db: Session = Depends(get_db), user: User = Depends(c.current_user)):
    c.delete_task(db, user, task_id)
