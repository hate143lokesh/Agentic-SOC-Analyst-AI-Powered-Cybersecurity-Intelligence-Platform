
from pydantic import BaseModel, Field, field_validator
from typing import Literal
from datetime import datetime, timezone
from ipaddress import ip_address


class SecurityAlert(BaseModel):

    alert_id: str = Field(
        description="Unique identifier of the alert"
    )

    source: str = Field(
        description="System that generated the alert"
    )

    event_type: Literal[
        "failed_login",
        "successful_login",
        "malware_detection",
        "suspicious_network_traffic",
        "privilege_escalation"
    ]

    username: str | None = None

    source_ip: str | None = None

    failed_attempts: int = Field(
        default=0,
        ge=0
    )

    event_timestamp: datetime

    status: Literal[
        "new",
        "investigating",
        "resolved"
    ] = "new"

    @field_validator("source_ip")
    @classmethod
    def validate_ip(cls, value):
        if value is None:
            return value

        return str(ip_address(value))

    @field_validator("event_timestamp")
    @classmethod
    def validate_timestamp(cls, value):
        if value.tzinfo is None:
            raise ValueError(
                "Timestamp must include a timezone"
            )

        return value.astimezone(timezone.utc)
