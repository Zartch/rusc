import pytest
from domain.moderacion.estados import EstadoModeracion
from domain.moderacion.maquina_estados import transicionar, TransicionInvalida


def test_en_tramite_a_aprobado():
    nuevo = transicionar(EstadoModeracion.EN_TRAMITE, EstadoModeracion.APROBADO)
    assert nuevo == EstadoModeracion.APROBADO


def test_en_tramite_a_rechazado():
    nuevo = transicionar(EstadoModeracion.EN_TRAMITE, EstadoModeracion.RECHAZADO)
    assert nuevo == EstadoModeracion.RECHAZADO


def test_aprobado_a_rechazado_invalido():
    with pytest.raises(TransicionInvalida):
        transicionar(EstadoModeracion.APROBADO, EstadoModeracion.RECHAZADO)


def test_rechazado_a_aprobado_invalido():
    with pytest.raises(TransicionInvalida):
        transicionar(EstadoModeracion.RECHAZADO, EstadoModeracion.APROBADO)


def test_en_tramite_a_en_tramite_invalido():
    with pytest.raises(TransicionInvalida):
        transicionar(EstadoModeracion.EN_TRAMITE, EstadoModeracion.EN_TRAMITE)


def test_aprobado_a_aprobado_invalido():
    with pytest.raises(TransicionInvalida):
        transicionar(EstadoModeracion.APROBADO, EstadoModeracion.APROBADO)
