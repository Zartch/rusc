from dataclasses import dataclass
from typing import Optional

from domain.mensaje.entidades import Mensaje
from domain.mensaje.eventos import MensajeCreado
from domain.recurso.entidades import Recurso
from domain.mensaje.repositorio import IMensajeRepository
from domain.recurso.repositorio import IRecursoRepository
from domain.etiqueta.repositorio import IEtiquetaRepository
from domain.etiqueta.servicios import obtener_o_crear_etiquetas
from infraestructura.eventos.dispatcher import EventDispatcher


@dataclass
class ResultadoCrearRecurso:
    recurso_id: int
    post_debate_id: int


class CrearRecursoConDebateCasoDeUso:
    def __init__(
        self,
        mensaje_repo: IMensajeRepository,
        recurso_repo: IRecursoRepository,
        etiqueta_repo: IEtiquetaRepository,
        dispatcher: EventDispatcher,
    ):
        self._mensaje_repo = mensaje_repo
        self._recurso_repo = recurso_repo
        self._etiqueta_repo = etiqueta_repo
        self._dispatcher = dispatcher

    def ejecutar(
        self,
        descripcion: str,
        url: str,
        entradilla: str,
        autor_id: int,
        celda_id: int,
        cuerpo: str = '',
        adjunto_path: Optional[str] = None,
        etiqueta_nombres_o_ids: Optional[list[str]] = None,
    ) -> ResultadoCrearRecurso:
        # 1. Crear post debate (titulo truncado a 40 chars para cumplir invariante)
        titulo_debate = descripcion[:40] if descripcion else (url[:40] if url else 'Recurs')
        post_debate = Mensaje(
            titulo=titulo_debate,
            texto=f'Discussio del recurs: \n {entradilla}',
            autor_id=autor_id,
            celda_id=celda_id,
        )
        post_debate_id = self._mensaje_repo.guardar(post_debate)

        # 2. Crear recurso
        recurso = Recurso(
            descripcion=descripcion,
            url=url,
            entradilla=entradilla,
            cuerpo=cuerpo,
            autor_id=autor_id,
            celda_id=celda_id,
            adjunto_path=adjunto_path,
            post_debate_id=post_debate_id,
        )
        recurso_id = self._recurso_repo.guardar(recurso)

        # 3. Asociar recurso al post debate
        self._mensaje_repo.agregar_recursos(post_debate_id, [recurso_id])
        self._recurso_repo.asignar_post_debate(recurso_id, post_debate_id)

        # 4. Resolver etiquetas
        if etiqueta_nombres_o_ids:
            etiqueta_ids = obtener_o_crear_etiquetas(
                etiqueta_nombres_o_ids, celda_id, self._etiqueta_repo,
            )
            self._recurso_repo.agregar_etiquetas(recurso_id, etiqueta_ids)

        # 5. Publicar evento
        self._dispatcher.publicar(MensajeCreado(
            mensaje_id=post_debate_id,
            autor_id=autor_id,
            celda_id=celda_id,
            es_raiz=True,
        ))

        return ResultadoCrearRecurso(
            recurso_id=recurso_id,
            post_debate_id=post_debate_id,
        )
