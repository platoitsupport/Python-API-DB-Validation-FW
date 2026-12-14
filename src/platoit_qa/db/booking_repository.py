from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from platoit_qa.db.models import Booking


class BookingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def find_by_id(self, booking_id: int) -> Booking | None:
        return self._session.get(Booking, booking_id)

    def count_by_last_name(self, last_name: str) -> int:
        count = self._session.scalar(
            select(func.count())
            .select_from(Booking)
            .where(Booking.last_name == last_name)
        )
        return int(count or 0)

    def delete_by_ids(self, booking_ids: list[int]) -> None:
        if not booking_ids:
            return
        self._session.execute(delete(Booking).where(Booking.id.in_(booking_ids)))
        self._session.commit()
