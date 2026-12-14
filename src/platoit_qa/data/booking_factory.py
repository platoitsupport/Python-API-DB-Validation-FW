import secrets
from datetime import date, timedelta

from platoit_qa.models.booking import BookingPayload


def create_booking_payload(room_id: int, nights: int) -> BookingPayload:
    if isinstance(room_id, bool) or not isinstance(room_id, int) or room_id < 1:
        raise ValueError("room_id must be a positive integer")
    if isinstance(nights, bool) or not isinstance(nights, int) or nights < 1:
        raise ValueError("nights must be a positive integer")

    check_in = date.today() + timedelta(days=45)
    return BookingPayload(
        room_id=room_id,
        first_name="PlatoIT",
        last_name=f"Test-{secrets.token_hex(6)}",
        deposit_paid=True,
        check_in=check_in,
        check_out=check_in + timedelta(days=nights),
    )
