"""Acceso a MongoDB y consultas de disponibilidad."""

from datetime import datetime
from typing import Any

from pymongo import MongoClient


class ReservationRepository:
    def __init__(self, client: MongoClient, database: str, collection: str):
        self.client = client
        self.collection = client[database][collection]

    def ping(self) -> None:
        self.client.admin.command("ping")

    def list_all(self) -> list[dict[str, Any]]:
        return [self._to_public(document) for document in self.collection.find().sort("start_at", 1)]

    def get(self, reservation_id: str) -> dict[str, Any] | None:
        document = self.collection.find_one({"_id": reservation_id})
        return self._to_public(document) if document else None

    def has_overlap(
        self,
        space_id: str,
        start_at: datetime,
        end_at: datetime,
        exclude_id: str | None = None,
    ) -> bool:
        # Ambas desigualdades deben cumplirse en el MISMO espacio.
        # $lt y $gt son estrictos: las reservas contiguas no se cruzan.
        query: dict[str, Any] = {
            "space_id": space_id,
            "start_at": {"$lt": end_at},
            "end_at": {"$gt": start_at},
        }
        # Al modificar, la reserva no debe entrar en conflicto consigo misma.
        if exclude_id is not None:
            query["_id"] = {"$ne": exclude_id}
        return self.collection.find_one(query, {"_id": 1}) is not None

    def insert(self, reservation: dict[str, Any]) -> dict[str, Any]:
        # La API usa id; MongoDB usa _id. Conservamos el mismo identificador.
        document = {**reservation, "_id": reservation["id"]}
        del document["id"]
        self.collection.insert_one(document)
        return self._to_public(document)

    def replace(self, reservation_id: str, reservation: dict[str, Any]) -> dict[str, Any] | None:
        document = {**reservation, "_id": reservation_id}
        self.collection.replace_one({"_id": reservation_id}, document)
        return self.get(reservation_id)

    def delete(self, reservation_id: str) -> bool:
        return self.collection.delete_one({"_id": reservation_id}).deleted_count == 1

    @staticmethod
    def _to_public(document: dict[str, Any]) -> dict[str, Any]:
        return {"id": document["_id"], **{key: value for key, value in document.items() if key != "_id"}}
