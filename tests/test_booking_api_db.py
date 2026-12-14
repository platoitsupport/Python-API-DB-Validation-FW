import allure
import pytest
import requests

from platoit_qa.api.booking_api import BookingApi
from platoit_qa.data.booking_factory import create_booking_payload
from platoit_qa.db.booking_repository import BookingRepository
from platoit_qa.models.booking import BookingResponse


def _track_created_booking(response: requests.Response, booking_ids: list[int]) -> None:
    body: object = response.json()
    if isinstance(body, dict):
        booking_id = body.get("id")
        if (
            isinstance(booking_id, int)
            and not isinstance(booking_id, bool)
            and booking_id > 0
        ):
            booking_ids.append(booking_id)


@pytest.mark.api
@pytest.mark.db
@pytest.mark.parametrize(
    ("room_id", "nights"),
    [(1, 2), (2, 3)],
    ids=("room-1-two-nights", "room-2-three-nights"),
)
@allure.feature("Booking API and PostgreSQL")
@allure.story("Persist a valid booking")
def test_created_booking_matches_postgres_row(
    booking_api: BookingApi,
    booking_repository: BookingRepository,
    created_booking_ids: list[int],
    room_id: int,
    nights: int,
) -> None:
    payload = create_booking_payload(room_id, nights)

    with allure.step("Create a booking through the HTTP API"):
        response = booking_api.create_booking(payload)
        _track_created_booking(response, created_booking_ids)
        assert response.status_code == 201, response.text
        created = BookingResponse.model_validate_json(response.content, strict=True)

    with allure.step("Validate the response and matching persisted row"):
        assert created.room_id == payload.room_id
        assert created.first_name == payload.first_name
        assert created.last_name == payload.last_name
        assert created.deposit_paid is payload.deposit_paid
        assert created.check_in == payload.check_in
        assert created.check_out == payload.check_out

        row = booking_repository.find_by_id(created.id)
        assert row is not None
        assert row.room_id == payload.room_id
        assert row.first_name == payload.first_name
        assert row.last_name == payload.last_name
        assert row.deposit_paid is payload.deposit_paid
        assert row.check_in == payload.check_in
        assert row.check_out == payload.check_out


@pytest.mark.api
@pytest.mark.db
@allure.feature("Booking API and PostgreSQL")
@allure.story("Reject invalid payload without writing")
def test_invalid_booking_is_not_persisted(
    booking_api: BookingApi,
    booking_repository: BookingRepository,
) -> None:
    payload = create_booking_payload(room_id=777, nights=2)
    invalid_payload = payload.model_dump(mode="json")
    invalid_payload["first_name"] = ""

    response = booking_api.create_booking(invalid_payload)

    assert response.status_code == 422, response.text
    assert booking_repository.count_by_last_name(payload.last_name) == 0


@pytest.mark.api
@pytest.mark.db
@allure.feature("Booking API and PostgreSQL")
@allure.story("Prevent overlapping stays")
def test_overlapping_booking_is_rejected_without_database_write(
    booking_api: BookingApi,
    booking_repository: BookingRepository,
    created_booking_ids: list[int],
) -> None:
    original_payload = create_booking_payload(room_id=999, nights=2)
    original_response = booking_api.create_booking(original_payload)
    _track_created_booking(original_response, created_booking_ids)

    assert original_response.status_code == 201, original_response.text
    original = BookingResponse.model_validate_json(original_response.content, strict=True)

    conflicting_payload = create_booking_payload(room_id=999, nights=2).model_copy(
        update={
            "check_in": original_payload.check_in,
            "check_out": original_payload.check_out,
        }
    )
    conflict_response = booking_api.create_booking(conflicting_payload)

    assert conflict_response.status_code == 409, conflict_response.text
    assert booking_repository.count_by_last_name(conflicting_payload.last_name) == 0

    original_row = booking_repository.find_by_id(original.id)
    assert original_row is not None
    assert original_row.last_name == original_payload.last_name
