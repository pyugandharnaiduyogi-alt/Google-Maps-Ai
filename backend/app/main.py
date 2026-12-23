import json
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import create_access_token, current_user, hash_password, verify_password
from app.config import get_settings
from app.database import Base, engine, get_db
from app.models import Trip, User
from app.planner import generate_plan
from app.schemas import AuthRequest, TokenResponse, TripRequest, TripResponse, TripUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


settings = get_settings()
app = FastAPI(title="Google Maps AI Travel Planner", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "mode": "demo" if settings.demo_mode else "live"}


@app.post("/auth/register", response_model=TokenResponse)
def register(payload: AuthRequest, db: Session = Depends(get_db)) -> TokenResponse:
    existing = db.scalar(select(User).where(User.email == payload.email.lower()))
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")
    user = User(email=payload.email.lower(), password_hash=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return TokenResponse(access_token=create_access_token(user.id), email=user.email)


@app.post("/auth/login", response_model=TokenResponse)
def login(payload: AuthRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return TokenResponse(access_token=create_access_token(user.id), email=user.email)


@app.post("/trips/plan")
async def plan_trip(payload: TripRequest) -> dict:
    return (await generate_plan(payload)).model_dump()


@app.post("/trips", response_model=TripResponse)
async def save_trip(
    payload: TripRequest,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> TripResponse:
    plan = await generate_plan(payload)
    trip = Trip(
        user_id=user.id,
        title=plan.title,
        origin=payload.origin,
        destination=payload.destination,
        duration_days=payload.duration_days,
        budget=payload.budget,
        interests=payload.interests,
        itinerary_json=plan.model_dump_json(),
        source=plan.source,
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip_response(trip)


@app.get("/trips", response_model=list[TripResponse])
def list_trips(user: User = Depends(current_user), db: Session = Depends(get_db)) -> list[TripResponse]:
    trips = db.scalars(select(Trip).where(Trip.user_id == user.id).order_by(Trip.updated_at.desc())).all()
    return [trip_response(trip) for trip in trips]


@app.patch("/trips/{trip_id}", response_model=TripResponse)
def rename_trip(
    trip_id: int,
    payload: TripUpdate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> TripResponse:
    trip = owned_trip(trip_id, user, db)
    trip.title = payload.title
    db.commit()
    db.refresh(trip)
    return trip_response(trip)


@app.delete("/trips/{trip_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_trip(trip_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)) -> None:
    db.delete(owned_trip(trip_id, user, db))
    db.commit()


def owned_trip(trip_id: int, user: User, db: Session) -> Trip:
    trip = db.get(Trip, trip_id)
    if not trip or trip.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Trip not found")
    return trip


def trip_response(trip: Trip) -> TripResponse:
    plan = json.loads(trip.itinerary_json)
    plan["title"] = trip.title
    return TripResponse(
        id=trip.id,
        origin=trip.origin,
        destination=trip.destination,
        duration_days=trip.duration_days,
        budget=trip.budget,
        interests=trip.interests,
        created_at=trip.created_at,
        updated_at=trip.updated_at,
        **plan,
    )
    
def root():
    return {"message": "Backend is running"}

from fastapi.responses import RedirectResponse

@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/docs")

