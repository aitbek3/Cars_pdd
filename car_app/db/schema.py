from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr
from enum import Enum


class UserCreateSchema(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserLoginSchema(BaseModel):
    username: str
    password: str


class UserResponseSchema(BaseModel):
    id: int
    email: EmailStr
    username: str
    created_at: datetime

    class Config:
        from_attributes = True  # SQLAlchemy 2.0

class UserUpdateSchema(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None


class CategorySchema(BaseModel):
    id: int
    category_name: str

    class Config:
        from_attributes = True


class DifficultyEnum(str, Enum):
    easy = "easy"
    medium = "medium"
    advanced = "advanced"


class QuestionSchema(BaseModel):
    id: int
    text: str
    category_id: int
    difficulty: DifficultyEnum
    explanation: str

    class Config:
        from_attributes = True


class AnswerOptionSchema(BaseModel):
    id: int
    question_id: int
    text: str
    is_correct: bool

    class Config:
        from_attributes = True


class ExamSchema(BaseModel):
    id: int
    user_id: int
    score: Optional[int]
    status: str
    started_at: datetime
    finished_at: Optional[datetime]

    class Config:
        from_attributes = True


class VideoSchema(BaseModel):
    id: int
    title: str
    description: Optional[str]
    url: str

    class Config:
        from_attributes = True


class AIPredictionLogSchema(BaseModel):
    id: int
    user_id: int
    image_url: str
    predicted_label: str
    confidence: float
    created_at: datetime

    class Config:
        from_attributes = True

