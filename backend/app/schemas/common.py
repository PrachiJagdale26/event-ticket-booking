"""Reusable field types."""
from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated

from pydantic import AwareDatetime, Field, PlainSerializer


def _to_utc_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


# Money is a Decimal internally (no float rounding errors) but a JSON number on the wire.
Money = Annotated[
    Decimal,
    Field(ge=0, max_digits=10, decimal_places=2),
    PlainSerializer(float, return_type=float, when_used="json"),
]

# Datetimes must carry a timezone on input and are always returned in UTC ("...Z").
UtcDatetime = Annotated[AwareDatetime, PlainSerializer(_to_utc_iso, return_type=str, when_used="json")]
