from xarxa.post.models import Vote


def voted_posts_ids(request):
    """
    Añade 'voted' al contexto de todos los templates.
    Reemplaza el patrón que aparece en 5+ vistas.
    """
    if not (hasattr(request, 'user') and request.user.is_authenticated()):
        return {'voted': []}
    qs = Vote.objects.filter(voter=request.user)
    celda = getattr(request, 'celda', None)
    if celda is not None:
        qs = qs.filter(post__cela=celda)
    return {'voted': list(qs.values_list('post_id', flat=True))}
