from typing import Optional
from django.db.models import F
from xarxa.post.models import Post
from domain.mensaje.entidades import Mensaje
from domain.moderacion.estados import EstadoModeracion


class DjangoMensajeRepository:
    def guardar(self, mensaje: Mensaje) -> int:
        post = Post.objects.create(
            titol=mensaje.titulo,
            text=mensaje.texto,
            autor_id=mensaje.autor_id,
            cela_id=mensaje.celda_id,
            pare_id=mensaje.padre_id,
            moderacio=mensaje.moderacion.value,
        )
        return post.pk

    def obtener_por_id(self, mensaje_id: int) -> Optional[Mensaje]:
        post = Post.objects.filter(pk=mensaje_id).first()
        if post is None:
            return None
        return Mensaje(
            titulo=post.titol,
            texto=post.text,
            autor_id=post.autor_id,
            celda_id=post.cela_id,
            padre_id=post.pare_id,
            moderacion=EstadoModeracion(post.moderacio),
            etiqueta_ids=list(post.etiquetes.values_list('pk', flat=True)),
            recurso_ids=list(post.recursos.values_list('pk', flat=True)),
        )

    def obtener_raiz(self, mensaje_id: int) -> int:
        current_id = mensaje_id
        while True:
            parent_id = Post.objects.filter(pk=current_id).values_list('pare_id', flat=True).first()
            if parent_id is None:
                return current_id
            current_id = parent_id

    def actualizar_num_comments_ancestros(self, mensaje_id: int) -> None:
        current_id = Post.objects.filter(pk=mensaje_id).values_list('pare_id', flat=True).first()
        ancestro_ids = []
        while current_id is not None:
            ancestro_ids.append(current_id)
            current_id = Post.objects.filter(pk=current_id).values_list('pare_id', flat=True).first()
        if ancestro_ids:
            Post.objects.filter(pk__in=ancestro_ids).update(num_comments=F('num_comments') + 1)

    def agregar_etiquetas(self, mensaje_id: int, etiqueta_ids: list[int]) -> None:
        post = Post.objects.get(pk=mensaje_id)
        post.etiquetes.add(*etiqueta_ids)

    def agregar_recursos(self, mensaje_id: int, recurso_ids: list[int]) -> None:
        post = Post.objects.get(pk=mensaje_id)
        post.recursos.add(*recurso_ids)
