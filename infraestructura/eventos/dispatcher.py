from collections import defaultdict
from typing import Callable, Type

from domain.eventos.base import DomainEvent


class EventDispatcher:
    def __init__(self):
        self._handlers: dict[Type[DomainEvent], list[Callable]] = defaultdict(list)

    def registrar(self, tipo_evento: Type[DomainEvent], handler: Callable) -> None:
        self._handlers[tipo_evento].append(handler)

    def publicar(self, evento: DomainEvent) -> None:
        for handler in self._handlers[type(evento)]:
            handler(evento)
