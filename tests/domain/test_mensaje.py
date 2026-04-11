import pytest
from domain.mensaje.entidades import Mensaje
from domain.moderacion.estados import EstadoModeracion


def test_crear_mensaje_raiz():
    m = Mensaje(
        titulo='Test',
        texto='Contenido',
        autor_id=1,
        celda_id=1,
    )
    assert m.padre_id is None
    assert m.moderacion == EstadoModeracion.EN_TRAMITE
    assert m.etiqueta_ids == []
    assert m.recurso_ids == []


def test_crear_mensaje_respuesta():
    m = Mensaje(
        titulo='Re:Test',
        texto='Respuesta',
        autor_id=1,
        celda_id=1,
        padre_id=42,
    )
    assert m.padre_id == 42


def test_titulo_no_vacio():
    with pytest.raises(ValueError):
        Mensaje(
            titulo='',
            texto='Algo',
            autor_id=1,
            celda_id=1,
        )


def test_titulo_max_length():
    with pytest.raises(ValueError):
        Mensaje(
            titulo='x' * 41,
            texto='Algo',
            autor_id=1,
            celda_id=1,
        )
