from typing import Protocol

from domain.eventos.base import DomainEvent


class IEventDispatcher(Protocol):
    def publicar(self, evento: DomainEvent) -> None:
        ...
