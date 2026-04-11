from typing import Optional
from xarxa.recurs.models import Recurs
from domain.recurso.entidades import Recurso
from domain.moderacion.estados import EstadoModeracion


class DjangoRecursoRepository:
    def guardar(self, recurso: Recurso) -> int:
        rec = Recurs.objects.create(
            descripcio=recurso.descripcion,
            url=recurso.url,
            entradilla=recurso.entradilla,
            cuerpo=recurso.cuerpo,
            autor=str(recurso.autor_id),
            cela_id=recurso.celda_id,
            moderacio=recurso.moderacion.value,
        )
        if recurso.adjunto_path:
            rec.adjunt.name = recurso.adjunto_path
            rec.save()
        return rec.pk

    def obtener_por_id(self, recurso_id: int) -> Optional[Recurso]:
        rec = Recurs.objects.filter(pk=recurso_id).first()
        if rec is None:
            return None
        return Recurso(
            descripcion=rec.descripcio,
            url=rec.url,
            entradilla=rec.entradilla,
            cuerpo=rec.cuerpo,
            autor_id=int(rec.autor) if rec.autor else 0,
            celda_id=rec.cela_id,
            moderacion=EstadoModeracion(rec.moderacio),
            adjunto_path=rec.adjunt.name if rec.adjunt else None,
            etiqueta_ids=list(rec.etiquetes.values_list('pk', flat=True)),
            post_debate_id=rec.post_debat_id,
        )

    def obtener_o_crear(self, celda_id: int, descripcion: str, url: str) -> tuple[int, bool]:
        rec, created = Recurs.objects.get_or_create(
            cela_id=celda_id, descripcio=descripcion, url=url,
        )
        return rec.pk, created

    def agregar_etiquetas(self, recurso_id: int, etiqueta_ids: list[int]) -> None:
        rec = Recurs.objects.get(pk=recurso_id)
        rec.etiquetes.add(*etiqueta_ids)

    def asignar_post_debate(self, recurso_id: int, post_id: int) -> None:
        Recurs.objects.filter(pk=recurso_id).update(post_debat_id=post_id)
