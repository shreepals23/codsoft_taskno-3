import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from models import Task, User

SECRET = os.getenv("SECRET_KEY", "dev-only-secret-change-this-before-deploy")
oauth2 = OAuth2PasswordBearer(tokenUrl="/auth/login")


# ---------- Auth ----------
def hash_password(password, salt=None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)
    return f"{salt.hex()}${digest.hex()}"


def register(db: Session, data):
    user = User(username=data.username, password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Username already exists")
    return {"message": "User registered"}


def login(db: Session, username, password):
    user = db.query(User).filter_by(username=username).first()
    if user:
        salt = bytes.fromhex(user.password_hash.split("$")[0])
        if hmac.compare_digest(user.password_hash, hash_password(password, salt)):
            exp = datetime.now(timezone.utc) + timedelta(hours=2)
            token = jwt.encode({"sub": str(user.id), "exp": exp}, SECRET, algorithm="HS256")
            return {"access_token": token, "token_type": "bearer"}
    raise HTTPException(401, "Invalid username or password")


def current_user(token: str = Depends(oauth2), db: Session = Depends(get_db)):
    try:
        user_id = int(jwt.decode(token, SECRET, algorithms=["HS256"])["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(401, "Invalid or expired token")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(401, "User not found")
    return user


# ---------- Tasks ----------
def get_task(db, user, task_id):
    task = db.query(Task).filter_by(id=task_id, user_id=user.id).first()
    if not task:
        raise HTTPException(404, "Task not found")
    return task


def list_tasks(db, user, completed, search, priority, category):
    q = db.query(Task).filter(Task.user_id == user.id)
    if completed is not None:
        q = q.filter(Task.completed == completed)
    if search:
        q = q.filter(Task.title.contains(search, autoescape=True))
    if priority:
        q = q.filter(Task.priority == priority.value)
    if category:
        q = q.filter(Task.category == category)
    return q.order_by(Task.id).all()


def create_task(db, user, data):
    task = Task(**data.model_dump(), user_id=user.id)
    db.add(task)
    db.commit()
    return task


def update_task(db, user, task_id, data):
    task = get_task(db, user, task_id)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(task, key, value)
    db.commit()
    return task


def delete_task(db, user, task_id):
    db.delete(get_task(db, user, task_id))
    db.commit()
