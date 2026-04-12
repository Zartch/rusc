import pytest
from aplicacion.casos_uso.crear_recurso_con_debate import CrearRecursoConDebateCasoDeUso


class FakeMensajeRepo:
    def __init__(self):
        self._next_id = 1

    def guardar(self, mensaje):
        pid = self._next_id
        self._next_id += 1
        return pid

    def agregar_recursos(self, mensaje_id, recurso_ids):
        pass


class FakeRecursoRepo:
    def __init__(self):
        self._next_id = 100
        self._recursos = {}
        self._debate_asignado = {}
        self._etiquetas = {}

    def guardar(self, recurso):
        rid = self._next_id
        self._next_id += 1
        return rid

    def asignar_post_debate(self, recurso_id, post_id):
        self._debate_asignado[recurso_id] = post_id

    def agregar_etiquetas(self, recurso_id, etiqueta_ids):
        self._etiquetas[recurso_id] = etiqueta_ids


class FakeEtiquetaRepo:
    def obtener_por_id(self, etiqueta_id, celda_id):
        return etiqueta_id if etiqueta_id < 50 else None

    def crear(self, nombre, celda_id):
        return 200


class FakeDispatcher:
    def __init__(self):
        self.eventos = []

    def publicar(self, evento):
        self.eventos.append(evento)


def make_caso_uso():
    msg_repo = FakeMensajeRepo()
    rec_repo = FakeRecursoRepo()
    etq_repo = FakeEtiquetaRepo()
    dispatcher = FakeDispatcher()
    caso = CrearRecursoConDebateCasoDeUso(
        mensaje_repo=msg_repo,
        recurso_repo=rec_repo,
        etiqueta_repo=etq_repo,
        dispatcher=dispatcher,
    )
    return caso, msg_repo, rec_repo, dispatcher


def test_crear_recurso_crea_post_debate():
    caso, msg_repo, rec_repo, dispatcher = make_caso_uso()
    resultado = caso.ejecutar(
        descripcion='Un PDF',
        url='https://example.com/doc.pdf',
        entradilla='Documento sobre X',
        autor_id=1,
        celda_id=10,
    )
    assert resultado.recurso_id == 100
    assert resultado.post_debate_id == 1
    assert rec_repo._debate_asignado[100] == 1
    assert len(dispatcher.eventos) == 1
    assert dispatcher.eventos[0].es_raiz is True


def test_crear_recurso_con_etiquetas():
    caso, _, rec_repo, _ = make_caso_uso()
    resultado = caso.ejecutar(
        descripcion='Algo',
        url='https://example.com',
        entradilla='Texto',
        autor_id=1,
        celda_id=10,
        etiqueta_nombres_o_ids=['1', 'NuevaTag'],
    )
    assert rec_repo._etiquetas[100] == [1, 200]


def test_crear_recurso_con_adjunto():
    caso, _, _, _ = make_caso_uso()
    resultado = caso.ejecutar(
        descripcion='Informe',
        url='',
        entradilla='PDF adjunto',
        autor_id=1,
        celda_id=10,
        adjunto_path='documents/2026/04/informe.pdf',
    )
    assert resultado.recurso_id == 100
