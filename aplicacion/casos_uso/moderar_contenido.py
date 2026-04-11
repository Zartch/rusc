from domain.moderacion.estados import EstadoModeracion
from domain.moderacion.maquina_estados import transicionar
from domain.moderacion.eventos import ContenidoAprobado, ContenidoRechazado
from infraestructura.eventos.dispatcher import EventDispatcher


class ModerarContenidoCasoDeUso:
    def __init__(self, repo, dispatcher: EventDispatcher):
        self._repo = repo
        self._dispatcher = dispatcher

    def ejecutar(
        self,
        content_type: str,
        object_id: int,
        moderador_id: int,
        accion: str,
        motivo: str = '',
    ) -> None:
        estado_actual = self._repo.obtener_estado(content_type, object_id)

        if accion == 'aprobar':
            nuevo_estado = EstadoModeracion.APROBADO
        elif accion == 'rechazar':
            nuevo_estado = EstadoModeracion.RECHAZADO
        else:
            raise ValueError(f'Acción no reconocida: {accion}')

        # Raises TransicionInvalida if transition is not allowed
        transicionar(estado_actual, nuevo_estado)

        if accion == 'rechazar' and not motivo.strip():
            raise ValueError('Se debe indicar un motivo para el rechazo')

        self._repo.actualizar_estado(content_type, object_id, nuevo_estado)

        if accion == 'rechazar':
            self._repo.agregar_comentario_moderacion(
                content_type, object_id, moderador_id, motivo,
            )

        if nuevo_estado == EstadoModeracion.APROBADO:
            self._dispatcher.publicar(ContenidoAprobado(
                content_type=content_type,
                object_id=object_id,
                moderador_id=moderador_id,
            ))
        else:
            self._dispatcher.publicar(ContenidoRechazado(
                content_type=content_type,
                object_id=object_id,
                moderador_id=moderador_id,
                motivo=motivo,
            ))
