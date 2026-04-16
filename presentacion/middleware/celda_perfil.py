from django.shortcuts import get_object_or_404
from cela.models import Cela
from xarxa.usuari.models import UserProfile


class CeldaYPerfilMiddleware(object):
    """
    Adjunta request.celda y request.perfil_celda.
    Reemplaza el patrón get_cela() + UserProfile.get_or_create()
    que aparece en 15+ vistas.
    """

    def process_request(self, request):
        cela_pk = request.session.get('cell', 'NoCell')
        if cela_pk == 'NoCell' or not request.user.is_authenticated():
            request.celda = None
            request.perfil_celda = None
            return None

        request.celda = get_object_or_404(Cela, pk=cela_pk)

        request.perfil_celda = UserProfile.objects.filter(
            user=request.user, cela=request.celda,
        ).first()
        if request.perfil_celda is None:
            request.perfil_celda, _ = UserProfile.objects.get_or_create(
                user=request.user, cela=request.celda,
            )
        return None
