from typing import Protocol


class IEtiquetaRepository(Protocol):
    def obtener_por_id(self, etiqueta_id: int, celda_id: int) -> int | None:
        """Retorna el ID si existe, None si no."""
        ...

    def crear(self, nombre: str, celda_id: int) -> int:
        """Crea una etiqueta y retorna su ID."""
        ...

    def obtener_ids_por_celda(self, celda_id: int) -> dict[str, int]:
        """Retorna {nombre: id} de todas las etiquetas de una celda."""
        ...
