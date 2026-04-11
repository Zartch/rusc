from typing import Optional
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
        post = Post.objects.get(pk=mensaje_id)
        current = post
        while current.pare is not None:
            current = current.pare
        return current.pk

    def actualizar_num_comments_ancestros(self, mensaje_id: int) -> None:
        post = Post.objects.get(pk=mensaje_id)
        ancestro = post.pare
        while ancestro is not None:
            ancestro.num_comments = ancestro.num_comments + 1
            ancestro.save()
            ancestro = ancestro.pare

    def agregar_etiquetas(self, mensaje_id: int, etiqueta_ids: list[int]) -> None:
        post = Post.objects.get(pk=mensaje_id)
        post.etiquetes.add(*etiqueta_ids)

    def agregar_recursos(self, mensaje_id: int, recurso_ids: list[int]) -> None:
        post = Post.objects.get(pk=mensaje_id)
        post.recursos.add(*recurso_ids)
