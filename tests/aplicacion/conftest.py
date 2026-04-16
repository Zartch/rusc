import pytest


class FakeDispatcher:
    def __init__(self):
        self.eventos = []

    def publicar(self, evento):
        self.eventos.append(evento)


class FakeEtiquetaRepo:
    def obtener_por_id(self, etiqueta_id, celda_id):
        return etiqueta_id if etiqueta_id < 50 else None

    def crear(self, nombre, celda_id):
        return 200


@pytest.fixture
def fake_dispatcher():
    return FakeDispatcher()


@pytest.fixture
def fake_etiqueta_repo():
    return FakeEtiquetaRepo()
