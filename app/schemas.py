"""Modelos de entrada y salida del contrato HTTP."""

from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ReservationFields(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    space_id: str = Field(min_length=1, max_length=40)
    requester: str = Field(min_length=2, max_length=100)
    start_at: datetime
    end_at: datetime
    purpose: str = Field(min_length=3, max_length=240)

    # Primero valida cada fecha y la convierte al mismo reloj (UTC).
    @field_validator("start_at", "end_at")
    @classmethod
    def require_timezone_offset(cls, value: datetime) -> datetime:
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("La fecha debe incluir zona horaria, por ejemplo -05:00 o Z")
        return value.astimezone(timezone.utc)

    # Después compara los dos campos; un campo aislado no conoce todo el intervalo.
    @model_validator(mode="after")
    def start_must_precede_end(self) -> "ReservationFields":
        if self.start_at >= self.end_at:
            raise ValueError("start_at debe ser anterior a end_at")
        return self


class ReservationCreate(ReservationFields):
    """Campos que envía el cliente al crear una reserva."""


class ReservationUpdate(ReservationFields):
    """PUT reemplaza todos los campos editables de la reserva."""


class ReservationOut(ReservationFields):
    """Representación pública con el identificador asignado por el servidor."""

    id: str


class SpaceOut(BaseModel):
    id: str
    name: str
    capacity: int
