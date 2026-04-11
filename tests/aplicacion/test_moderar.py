import pytest
from aplicacion.casos_uso.moderar_contenido import ModerarContenidoCasoDeUso
from domain.moderacion.estados import EstadoModeracion
from domain.moderacion.maquina_estados import TransicionInvalida


class FakeContenidoRepo:
    def __init__(self):
        self._estados = {}
        self._comentarios = {}

    def obtener_estado(self, content_type, object_id):
        return self._estados.get((content_type, object_id), EstadoModeracion.EN_TRAMITE)

    def actualizar_estado(self, content_type, object_id, nuevo_estado):
        self._estados[(content_type, object_id)] = nuevo_estado

    def agregar_comentario_moderacion(self, content_type, object_id, autor_id, texto):
        self._comentarios[(content_type, object_id)] = texto

    def obtener_autor_id(self, content_type, object_id):
        return 99


class FakeDispatcher:
    def __init__(self):
        self.eventos = []

    def publicar(self, evento):
        self.eventos.append(evento)


def make_caso_uso():
    repo = FakeContenidoRepo()
    dispatcher = FakeDispatcher()
    caso = ModerarContenidoCasoDeUso(repo=repo, dispatcher=dispatcher)
    return caso, repo, dispatcher


def test_aprobar_post():
    caso, repo, dispatcher = make_caso_uso()
    caso.ejecutar(
        content_type='post',
        object_id=1,
        moderador_id=10,
        accion='aprobar',
    )
    assert repo._estados[('post', 1)] == EstadoModeracion.APROBADO
    assert len(dispatcher.eventos) == 1


def test_rechazar_post_con_motivo():
    caso, repo, dispatcher = make_caso_uso()
    caso.ejecutar(
        content_type='post',
        object_id=1,
        moderador_id=10,
        accion='rechazar',
        motivo='Contenido inapropiado',
    )
    assert repo._estados[('post', 1)] == EstadoModeracion.RECHAZADO
    assert repo._comentarios[('post', 1)] == 'Contenido inapropiado'


def test_rechazar_sin_motivo_falla():
    caso, _, _ = make_caso_uso()
    with pytest.raises(ValueError, match='motivo'):
        caso.ejecutar(
            content_type='post',
            object_id=1,
            moderador_id=10,
            accion='rechazar',
        )


def test_aprobar_ya_aprobado_falla():
    caso, repo, _ = make_caso_uso()
    repo._estados[('post', 1)] = EstadoModeracion.APROBADO
    with pytest.raises(TransicionInvalida):
        caso.ejecutar(
            content_type='post',
            object_id=1,
            moderador_id=10,
            accion='rechazar',
        )
