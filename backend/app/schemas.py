from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class AuthRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    email: EmailStr


class TripRequest(BaseModel):
    origin: str = Field(min_length=2, max_length=200)
    destination: str = Field(min_length=2, max_length=200)
    duration_days: int = Field(ge=1, le=30)
    budget: int = Field(ge=100, le=10_000_000)
    interests: str = Field(max_length=500, default="")


class TripPlan(BaseModel):
    title: str
    summary: str
    source: str
    warnings: list[str]
    days: list[dict]
    estimated_cost: int


class TripResponse(TripPlan):
    id: int
    origin: str
    destination: str
    duration_days: int
    budget: int
    interests: str
    created_at: datetime
    updated_at: datetime


class TripUpdate(BaseModel):
    title: str = Field(min_length=1, max_length=200)

