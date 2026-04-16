from pydantic import model_validator

from domain.eventos.base import DomainEvent


class MensajeCreado(DomainEvent):
    mensaje_id: int
    autor_id: int
    celda_id: int
    padre_id: int | None = None
    es_raiz: bool = True

    @model_validator(mode='after')
    def sincronizar_es_raiz(self) -> 'MensajeCreado':
        object.__setattr__(self, 'es_raiz', self.padre_id is None)
        return self
