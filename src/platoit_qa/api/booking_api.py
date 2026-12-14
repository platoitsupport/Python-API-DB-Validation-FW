from collections.abc import Mapping

import requests

from platoit_qa.models.booking import BookingPayload
from platoit_qa.settings import Settings


class BookingApi:
    def __init__(
        self,
        settings: Settings,
        session: requests.Session | None = None,
    ) -> None:
        self._base_url = settings.api_base_url
        self._timeout_seconds = settings.request_timeout_seconds
        self._session = session if session is not None else requests.Session()

    def health(self) -> requests.Response:
        return self._session.get(
            f"{self._base_url}/health",
            timeout=self._timeout_seconds,
        )

    def create_booking(
        self,
        payload: BookingPayload | Mapping[str, object],
    ) -> requests.Response:
        body = payload.model_dump(mode="json") if isinstance(payload, BookingPayload) else payload
        return self._session.post(
            f"{self._base_url}/api/bookings",
            json=body,
            headers={"Accept": "application/json"},
            timeout=self._timeout_seconds,
        )

    def close(self) -> None:
        self._session.close()
