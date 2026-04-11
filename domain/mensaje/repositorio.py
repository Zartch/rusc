from typing import Protocol, Optional
from domain.mensaje.entidades import Mensaje


class IMensajeRepository(Protocol):
    def guardar(self, mensaje: Mensaje) -> int:
        """Persiste un mensaje y retorna su ID."""
        ...

    def obtener_por_id(self, mensaje_id: int) -> Optional[Mensaje]:
        ...

    def obtener_raiz(self, mensaje_id: int) -> int:
        """Retorna el ID del mensaje raíz del hilo."""
        ...

    def actualizar_num_comments_ancestros(self, mensaje_id: int) -> None:
        """Incrementa num_comments en todos los ancestros."""
        ...

    def agregar_etiquetas(self, mensaje_id: int, etiqueta_ids: list[int]) -> None:
        ...

    def agregar_recursos(self, mensaje_id: int, recurso_ids: list[int]) -> None:
        ...
