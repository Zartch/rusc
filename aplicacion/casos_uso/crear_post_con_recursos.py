from dataclasses import dataclass
from typing import Optional

from domain.mensaje.entidades import Mensaje
from domain.mensaje.eventos import MensajeCreado
from domain.mensaje.repositorio import IMensajeRepository
from domain.recurso.repositorio import IRecursoRepository
from domain.etiqueta.repositorio import IEtiquetaRepository
from domain.etiqueta.servicios import obtener_o_crear_etiquetas
from infraestructura.eventos.dispatcher import EventDispatcher


@dataclass
class ResultadoCrearPost:
    mensaje_id: int
    recurso_ids: list[int]


class CrearPostConRecursosCasoDeUso:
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
        titulo: str,
        texto: str,
        autor_id: int,
        celda_id: int,
        padre_id: Optional[int] = None,
        etiqueta_nombres_o_ids: Optional[list[str]] = None,
        recursos: Optional[list[dict]] = None,
    ) -> ResultadoCrearPost:
        # 1. Crear entidad de dominio (Pydantic valida invariantes)
        mensaje = Mensaje(
            titulo=titulo,
            texto=texto,
            autor_id=autor_id,
            celda_id=celda_id,
            padre_id=padre_id,
        )

        # 2. Persistir mensaje
        mensaje_id = self._mensaje_repo.guardar(mensaje)

        # 3. Resolver etiquetas
        if etiqueta_nombres_o_ids:
            etiqueta_ids = obtener_o_crear_etiquetas(
                etiqueta_nombres_o_ids, celda_id, self._etiqueta_repo,
            )
            self._mensaje_repo.agregar_etiquetas(mensaje_id, etiqueta_ids)

        # 4. Procesar recursos
        recurso_ids_creados = []
        for rec_data in (recursos or []):
            url = rec_data.get('url', '').strip()
            descripcion = rec_data.get('descripcion', '').strip()
            if not url:
                continue

            rec_id, fue_creado = self._recurso_repo.obtener_o_crear(
                celda_id, descripcion, url,
            )
            recurso_ids_creados.append(rec_id)

            if fue_creado:
                post_debate = Mensaje(
                    titulo=url[:40],
                    texto=f'Discussio del recurs: {descripcion}',
                    autor_id=autor_id,
                    celda_id=celda_id,
                )
                post_debate_id = self._mensaje_repo.guardar(post_debate)
                self._recurso_repo.asignar_post_debate(rec_id, post_debate_id)

        if recurso_ids_creados:
            self._mensaje_repo.agregar_recursos(mensaje_id, recurso_ids_creados)

        # 5. Actualizar num_comments en ancestros si es respuesta
        if padre_id is not None:
            self._mensaje_repo.actualizar_num_comments_ancestros(mensaje_id)

        # 6. Publicar evento de dominio
        es_raiz = padre_id is None
        self._dispatcher.publicar(MensajeCreado(
            mensaje_id=mensaje_id,
            autor_id=autor_id,
            celda_id=celda_id,
            padre_id=padre_id,
            es_raiz=es_raiz,
        ))

        return ResultadoCrearPost(
            mensaje_id=mensaje_id,
            recurso_ids=recurso_ids_creados,
        )
