import pytest
from domain.recurso.entidades import Recurso
from domain.moderacion.estados import EstadoModeracion


def test_crear_recurso_con_url():
    r = Recurso(
        descripcion='Un sitio web',
        url='https://example.com',
        entradilla='Texto introductorio',
        autor_id=1,
        celda_id=1,
    )
    assert r.moderacion == EstadoModeracion.EN_TRAMITE
    assert r.adjunto_path is None
    assert r.cuerpo == ''


def test_crear_recurso_con_adjunto():
    r = Recurso(
        descripcion='Un PDF',
        url='',
        entradilla='Documento adjunto',
        autor_id=1,
        celda_id=1,
        adjunto_path='documents/2026/04/10/archivo.pdf',
    )
    assert r.adjunto_path == 'documents/2026/04/10/archivo.pdf'


def test_entradilla_obligatoria():
    with pytest.raises(ValueError):
        Recurso(
            descripcion='Algo',
            url='https://example.com',
            entradilla='',
            autor_id=1,
            celda_id=1,
        )
