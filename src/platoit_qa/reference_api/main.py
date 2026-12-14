from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from platoit_qa.db.models import Booking
from platoit_qa.db.session import get_session
from platoit_qa.models.booking import BookingPayload, BookingResponse

app = FastAPI(
    title="PlatoIT Booking Reference API",
    description="A PostgreSQL-backed service target for API and database integration tests.",
    version="1.0.0",
)
DatabaseSession = Annotated[Session, Depends(get_session)]


@app.get("/health")
def health(session: DatabaseSession) -> dict[str, str]:
    session.execute(text("SELECT 1"))
    return {"status": "ok"}


@app.post(
    "/api/bookings",
    response_model=BookingResponse,
    status_code=201,
)
def create_booking(
    payload: BookingPayload,
    session: DatabaseSession,
) -> Booking:
    booking = Booking(
        room_id=payload.room_id,
        first_name=payload.first_name,
        last_name=payload.last_name,
        deposit_paid=payload.deposit_paid,
        check_in=payload.check_in,
        check_out=payload.check_out,
    )
    session.add(booking)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        if getattr(error.orig, "sqlstate", None) == "23P01":
            raise HTTPException(
                status_code=409,
                detail="Room is already booked for those dates.",
            ) from error
        raise

    session.refresh(booking)
    return booking
