from enum import Enum


class EstadoModeracion(str, Enum):
    EN_TRAMITE = 'E'
    APROBADO = 'A'
    RECHAZADO = 'R'
