from domain.eventos.base import DomainEvent
from infraestructura.eventos.dispatcher import EventDispatcher


class FakeEvent(DomainEvent):
    dato: str


def test_dispatcher_registra_y_ejecuta_handler():
    resultados = []

    def handler(evento: FakeEvent):
        resultados.append(evento.dato)

    dispatcher = EventDispatcher()
    dispatcher.registrar(FakeEvent, handler)
    dispatcher.publicar(FakeEvent(dato='hola'))

    assert resultados == ['hola']


def test_dispatcher_sin_handlers_no_falla():
    dispatcher = EventDispatcher()
    dispatcher.publicar(FakeEvent(dato='nada'))


def test_dispatcher_multiples_handlers():
    resultados = []

    dispatcher = EventDispatcher()
    dispatcher.registrar(FakeEvent, lambda e: resultados.append('a'))
    dispatcher.registrar(FakeEvent, lambda e: resultados.append('b'))
    dispatcher.publicar(FakeEvent(dato='x'))

    assert resultados == ['a', 'b']
