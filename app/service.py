"""Reglas del dominio de reservas, independientes de FastAPI."""

from uuid import uuid4

from . import config
from .repository import ReservationRepository
from .schemas import ReservationCreate, ReservationUpdate


class ReservationNotFound(Exception):
    pass


class UnknownSpace(Exception):
    pass


class ReservationConflict(Exception):
    pass


class ReservationService:
    def __init__(self, repository: ReservationRepository):
        self.repository = repository

    def list_reservations(self):
        return self.repository.list_all()

    def get_reservation(self, reservation_id: str):
        reservation = self.repository.get(reservation_id)
        if reservation is None:
            raise ReservationNotFound(reservation_id)
        return reservation

    def create_reservation(self, data: ReservationCreate):
        self._require_space(data.space_id)
        self._require_available(data.space_id, data.start_at, data.end_at)
        # Solo se guarda después de validar espacio y disponibilidad.
        reservation = data.model_dump()
        reservation["id"] = str(uuid4())
        return self.repository.insert(reservation)

    def update_reservation(self, reservation_id: str, data: ReservationUpdate):
        # Primero comprueba existencia; luego disponibilidad excluyendo su propio id.
        self.get_reservation(reservation_id)
        self._require_space(data.space_id)
        self._require_available(data.space_id, data.start_at, data.end_at, exclude_id=reservation_id)
        updated = self.repository.replace(reservation_id, data.model_dump())
        if updated is None:
            raise ReservationNotFound(reservation_id)
        return updated

    def delete_reservation(self, reservation_id: str) -> None:
        if not self.repository.delete(reservation_id):
            raise ReservationNotFound(reservation_id)

    @staticmethod
    def _require_space(space_id: str) -> None:
        if space_id not in config.SPACES:
            raise UnknownSpace(space_id)

    def _require_available(self, space_id, start_at, end_at, exclude_id=None) -> None:
        if self.repository.has_overlap(space_id, start_at, end_at, exclude_id=exclude_id):
            raise ReservationConflict(space_id)
