from xarxa.post.models import Vote


def voted_posts_ids(request):
    """
    Añade 'voted' al contexto de todos los templates.
    Reemplaza el patrón que aparece en 5+ vistas.
    """
    if hasattr(request, 'user') and request.user.is_authenticated():
        voted = list(Vote.objects.filter(voter=request.user).values_list('post_id', flat=True))
    else:
        voted = []
    return {'voted': voted}
