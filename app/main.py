"""Rutas HTTP para el recurso de reservas."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Response, status
from pymongo import MongoClient
from pymongo.errors import PyMongoError

from . import config
from .repository import ReservationRepository
from .schemas import ReservationCreate, ReservationOut, ReservationUpdate, SpaceOut
from .service import (
    ReservationConflict,
    ReservationNotFound,
    ReservationService,
    UnknownSpace,
)


def make_repository() -> ReservationRepository:
    if not config.MONGODB_URI:
        raise RuntimeError("Configura MONGODB_URI en el archivo local .env")
    client = MongoClient(config.MONGODB_URI, tz_aware=True, serverSelectionTimeoutMS=3000)
    return ReservationRepository(client, config.MONGODB_DB, config.MONGODB_COLLECTION)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Se conecta una vez al iniciar; las rutas reutilizan el servicio.
    repository = None
    try:
        repository = make_repository()
        repository.ping()  # Crear MongoClient por sí solo no comprueba conexión.
    except (PyMongoError, ValueError, RuntimeError):
        if repository is not None:
            repository.client.close()
        # No mostrar la excepción original: puede contener datos de conexión.
        raise RuntimeError(
            "No se pudo iniciar MongoDB. Revisa MONGODB_URI en .env, "
            "usuario, contraseña, permisos, IP autorizada y red. "
            "Consulta README.md; no compartas la URI."
        ) from None
    app.state.reservation_service = ReservationService(repository)
    try:
        yield
    finally:
        repository.client.close()


app = FastAPI(
    title="Reservas de espacios",
    description="API didáctica para practicar contratos REST, fechas y validaciones.",
    version="0.1.0",
    lifespan=lifespan,
)


def get_service() -> ReservationService:
    return app.state.reservation_service


# Traduce reglas del dominio al lenguaje que entiende el cliente HTTP.
def raise_http_error(error: Exception) -> None:
    if isinstance(error, ReservationNotFound):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reserva no encontrada")
    if isinstance(error, UnknownSpace):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Espacio fuera del catálogo de práctica")
    if isinstance(error, ReservationConflict):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El intervalo se cruza con otra reserva")
    raise error


@app.get("/espacios", response_model=list[SpaceOut], tags=["espacios"])
def list_spaces():
    return list(config.SPACES.values())


@app.get("/reservas", response_model=list[ReservationOut], tags=["reservas"])
def list_reservations():
    return get_service().list_reservations()


@app.get("/reservas/{reservation_id}", response_model=ReservationOut, tags=["reservas"])
def get_reservation(reservation_id: str):
    try:
        return get_service().get_reservation(reservation_id)
    except (ReservationNotFound, UnknownSpace, ReservationConflict) as error:
        raise_http_error(error)


# FastAPI convierte el JSON a ReservationCreate antes de ejecutar esta función.
@app.post("/reservas", response_model=ReservationOut, status_code=status.HTTP_201_CREATED, tags=["reservas"])
def create_reservation(data: ReservationCreate):
    try:
        return get_service().create_reservation(data)
    except (ReservationNotFound, UnknownSpace, ReservationConflict) as error:
        raise_http_error(error)


@app.put("/reservas/{reservation_id}", response_model=ReservationOut, tags=["reservas"])
def update_reservation(reservation_id: str, data: ReservationUpdate):
    try:
        return get_service().update_reservation(reservation_id, data)
    except (ReservationNotFound, UnknownSpace, ReservationConflict) as error:
        raise_http_error(error)


@app.delete("/reservas/{reservation_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["reservas"])
def delete_reservation(reservation_id: str):
    try:
        get_service().delete_reservation(reservation_id)
    except (ReservationNotFound, UnknownSpace, ReservationConflict) as error:
        raise_http_error(error)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
