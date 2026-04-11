from domain.eventos.base import DomainEvent


class MensajeCreado(DomainEvent):
    mensaje_id: int
    autor_id: int
    celda_id: int
    padre_id: int | None = None
    es_raiz: bool = True
