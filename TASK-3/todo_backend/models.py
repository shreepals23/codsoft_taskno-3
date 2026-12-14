from datetime import date
from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import Boolean, Column, Date, ForeignKey, Integer, String

from database import Base


# ---------- Database tables ----------
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)


class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    description = Column(String(1000), default="")
    completed = Column(Boolean, default=False, nullable=False)
    priority = Column(String(10), default="medium")
    category = Column(String(50), default="general")
    due_date = Column(Date)


# ---------- Request / response validation ----------
class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class UserIn(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=8, max_length=100)


class TaskIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, use_enum_values=True)
    title: str = Field(min_length=1, max_length=200)
    description: str = Field("", max_length=1000)
    priority: Priority = Priority.medium
    category: str = Field("general", min_length=1, max_length=50)
    due_date: Optional[date] = None


class TaskUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, use_enum_values=True)
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    priority: Optional[Priority] = None
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    due_date: Optional[date] = None

    @field_validator("title", "description", "priority", "category")
    @classmethod
    def not_null(cls, v):
        if v is None:
            raise ValueError("cannot be null")
        return v


class StatusIn(BaseModel):
    completed: bool


class TaskOut(TaskIn):
    model_config = ConfigDict(from_attributes=True, use_enum_values=True)
    id: int
    completed: bool
