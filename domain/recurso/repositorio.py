from typing import Protocol, Optional
from domain.recurso.entidades import Recurso


class IRecursoRepository(Protocol):
    def guardar(self, recurso: Recurso) -> int:
        """Persiste un recurso y retorna su ID."""
        ...

    def obtener_por_id(self, recurso_id: int) -> Optional[Recurso]:
        ...

    def obtener_o_crear(self, celda_id: int, descripcion: str, url: str) -> tuple[int, bool]:
        """Retorna (recurso_id, fue_creado)."""
        ...

    def agregar_etiquetas(self, recurso_id: int, etiqueta_ids: list[int]) -> None:
        ...

    def asignar_post_debate(self, recurso_id: int, post_id: int) -> None:
        ...
