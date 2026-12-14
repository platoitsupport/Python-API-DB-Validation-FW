from datetime import date
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class BookingPayload(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", str_strip_whitespace=True)

    room_id: Annotated[int, Field(gt=0)]
    first_name: Annotated[str, Field(min_length=1)]
    last_name: Annotated[str, Field(min_length=1)]
    deposit_paid: bool
    check_in: date
    check_out: date

    @field_validator("check_in", "check_out", mode="before")
    @classmethod
    def parse_iso_date(cls, value: object) -> object:
        if not isinstance(value, str):
            return value
        try:
            parsed = date.fromisoformat(value)
        except ValueError as error:
            raise ValueError("date must use the ISO-8601 YYYY-MM-DD format") from error
        if parsed.isoformat() != value:
            raise ValueError("date must use the ISO-8601 YYYY-MM-DD format")
        return parsed

    @model_validator(mode="after")
    def validate_date_range(self) -> Self:
        if self.check_out <= self.check_in:
            raise ValueError("check_out must be after check_in")
        return self


class BookingResponse(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", from_attributes=True)

    id: Annotated[int, Field(gt=0)]
    room_id: Annotated[int, Field(gt=0)]
    first_name: Annotated[str, Field(min_length=1)]
    last_name: Annotated[str, Field(min_length=1)]
    deposit_paid: bool
    check_in: date
    check_out: date
