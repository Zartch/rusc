from domain.eventos.base import DomainEvent


class ContenidoAprobado(DomainEvent):
    content_type: str  # 'post', 'recurs', 'etiqueta'
    object_id: int
    moderador_id: int


class ContenidoRechazado(DomainEvent):
    content_type: str
    object_id: int
    moderador_id: int
    motivo: str
