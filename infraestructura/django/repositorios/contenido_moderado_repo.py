from domain.moderacion.estados import EstadoModeracion
from xarxa.post.models import Post


class DjangoContenidoModeradoRepo:
    """Adapter genérico para moderar contenido de tipo 'post'."""

    def obtener_estado(self, content_type: str, object_id: int) -> EstadoModeracion:
        if content_type == 'post':
            post = Post.objects.get(pk=object_id)
            return EstadoModeracion(post.moderacio)
        raise ValueError(f'content_type no soportado: {content_type}')

    def actualizar_estado(self, content_type: str, object_id: int, nuevo_estado: EstadoModeracion) -> None:
        if content_type == 'post':
            Post.objects.filter(pk=object_id).update(moderacio=nuevo_estado.value)

    def agregar_comentario_moderacion(self, content_type: str, object_id: int, autor_id: int, texto: str) -> None:
        if content_type == 'post':
            from django.contrib.auth.models import User
            post = Post.objects.get(pk=object_id)
            user = User.objects.get(pk=autor_id)
            post.missModeracio.create(author=user, body=texto)

    def obtener_autor_id(self, content_type: str, object_id: int) -> int:
        if content_type == 'post':
            return Post.objects.get(pk=object_id).autor_id
        raise ValueError(f'content_type no soportado: {content_type}')
