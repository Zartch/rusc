import pytest
from aplicacion.casos_uso.crear_post_con_recursos import CrearPostConRecursosCasoDeUso


class FakeMensajeRepo:
    def __init__(self):
        self._posts = {}
        self._next_id = 1
        self._etiquetas = {}
        self._recursos = {}
        self._comments_updated = []

    def guardar(self, mensaje):
        pid = self._next_id
        self._next_id += 1
        self._posts[pid] = mensaje
        return pid

    def obtener_raiz(self, mensaje_id):
        return mensaje_id

    def actualizar_num_comments_ancestros(self, mensaje_id):
        self._comments_updated.append(mensaje_id)

    def agregar_etiquetas(self, mensaje_id, etiqueta_ids):
        self._etiquetas[mensaje_id] = etiqueta_ids

    def agregar_recursos(self, mensaje_id, recurso_ids):
        self._recursos[mensaje_id] = recurso_ids


class FakeRecursoRepo:
    def __init__(self):
        self._next_id = 100
        self._recursos = {}

    def obtener_o_crear(self, celda_id, descripcion, url):
        key = (celda_id, descripcion, url)
        if key in self._recursos:
            return self._recursos[key], False
        rid = self._next_id
        self._next_id += 1
        self._recursos[key] = rid
        return rid, True

    def agregar_etiquetas(self, recurso_id, etiqueta_ids):
        pass

    def asignar_post_debate(self, recurso_id, post_id):
        pass


class FakeEtiquetaRepo:
    def obtener_por_id(self, etiqueta_id, celda_id):
        if etiqueta_id < 50:
            return etiqueta_id
        return None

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
    caso = CrearPostConRecursosCasoDeUso(
        mensaje_repo=msg_repo,
        recurso_repo=rec_repo,
        etiqueta_repo=etq_repo,
        dispatcher=dispatcher,
    )
    return caso, msg_repo, rec_repo, dispatcher


def test_crear_post_simple():
    caso, msg_repo, _, dispatcher = make_caso_uso()
    resultado = caso.ejecutar(
        titulo='Mi post',
        texto='Contenido del post',
        autor_id=1,
        celda_id=10,
        etiqueta_nombres_o_ids=['1', '2'],
    )
    assert resultado.mensaje_id == 1
    assert 1 in msg_repo._etiquetas
    assert len(dispatcher.eventos) == 1


def test_crear_post_respuesta_incrementa_comments():
    caso, msg_repo, _, _ = make_caso_uso()
    resultado = caso.ejecutar(
        titulo='Re:Algo',
        texto='Respuesta',
        autor_id=1,
        celda_id=10,
        padre_id=42,
    )
    assert resultado.mensaje_id == 1
    assert 1 in msg_repo._comments_updated


def test_crear_post_con_recurso_url():
    caso, msg_repo, rec_repo, _ = make_caso_uso()
    resultado = caso.ejecutar(
        titulo='Post con recurso',
        texto='Mira este link',
        autor_id=1,
        celda_id=10,
        recursos=[{'url': 'https://example.com', 'descripcion': 'Ejemplo'}],
    )
    assert resultado.mensaje_id == 1
    assert 1 in msg_repo._recursos
    assert len(msg_repo._recursos[1]) == 1
