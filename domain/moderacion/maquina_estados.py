from domain.moderacion.estados import EstadoModeracion

TRANSICIONES_VALIDAS: dict[EstadoModeracion, set[EstadoModeracion]] = {
    EstadoModeracion.EN_TRAMITE: {EstadoModeracion.APROBADO, EstadoModeracion.RECHAZADO},
    EstadoModeracion.APROBADO: set(),
    EstadoModeracion.RECHAZADO: set(),
}


class TransicionInvalida(Exception):
    def __init__(self, origen: EstadoModeracion, destino: EstadoModeracion):
        super().__init__(f'Transición inválida: {origen.value} → {destino.value}')
        self.origen = origen
        self.destino = destino


def transicionar(actual: EstadoModeracion, nuevo: EstadoModeracion) -> EstadoModeracion:
    if nuevo not in TRANSICIONES_VALIDAS[actual]:
        raise TransicionInvalida(actual, nuevo)
    return nuevo
