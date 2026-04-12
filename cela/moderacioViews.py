# -*- coding: utf-8 -*-
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages as notif_messages
from notifications import notify

from xarxa.etiqueta.models import Etiqueta
from cela.models import get_cela
from xarxa.post.models import Post
from xarxa.usuari.models import UserProfile, UserInfo







def acceptarRebutjarPost(request, pkpost, action):
    from django.db import transaction
    from aplicacion.casos_uso.moderar_contenido import ModerarContenidoCasoDeUso
    from domain.moderacion.maquina_estados import TransicionInvalida
    from domain.moderacion.eventos import ContenidoAprobado, ContenidoRechazado
    from infraestructura.eventos.dispatcher import EventDispatcher

    cela = get_cela(request)
    posts = Post.objects.filter(cela=cela).exclude(moderacio='A').exclude(moderacio='R')

    dispatcher = EventDispatcher()
    dispatcher.registrar(ContenidoAprobado, _handler_notificar_moderacion)
    dispatcher.registrar(ContenidoRechazado, _handler_notificar_moderacion)

    repo = _DjangoContenidoModeradoRepo()
    caso_uso = ModerarContenidoCasoDeUso(repo=repo, dispatcher=dispatcher)

    if action == 'OK':
        accion = 'aprobar'
        motivo = ''
    elif action == 'cancel':
        accion = 'rechazar'
        motivo = request.POST.get('text', '')
    else:
        notif_messages.add_message(request, notif_messages.INFO, "Acció no reconeguda", 'error')
        return render(request, 'moderacio/mode_post.html', {'posts': posts})

    try:
        with transaction.atomic():
            caso_uso.ejecutar(
                content_type='post',
                object_id=int(pkpost),
                moderador_id=request.user.pk,
                accion=accion,
                motivo=motivo,
            )
        notif_messages.add_message(request, notif_messages.INFO, "Moderació realitzada", 'success')
    except ValueError as e:
        notif_messages.add_message(request, notif_messages.WARNING, str(e), 'error')
    except TransicionInvalida as e:
        notif_messages.add_message(request, notif_messages.WARNING, str(e), 'error')

    return render(request, 'moderacio/mode_post.html', {'posts': posts})


class _DjangoContenidoModeradoRepo:
    """Adapter local — traduce el repo genérico a los modelos Django existentes."""

    def obtener_estado(self, content_type, object_id):
        from domain.moderacion.estados import EstadoModeracion
        if content_type == 'post':
            post = Post.objects.get(pk=object_id)
            return EstadoModeracion(post.moderacio)
        raise ValueError(f'content_type no soportado: {content_type}')

    def actualizar_estado(self, content_type, object_id, nuevo_estado):
        if content_type == 'post':
            Post.objects.filter(pk=object_id).update(moderacio=nuevo_estado.value)

    def agregar_comentario_moderacion(self, content_type, object_id, autor_id, texto):
        if content_type == 'post':
            from django.contrib.auth.models import User
            post = Post.objects.get(pk=object_id)
            user = User.objects.get(pk=autor_id)
            post.missModeracio.create(author=user, body=texto)

    def obtener_autor_id(self, content_type, object_id):
        if content_type == 'post':
            return Post.objects.get(pk=object_id).autor_id


def _handler_notificar_moderacion(evento):
    """Handler para eventos de moderación — notifica al autor del contenido."""
    if evento.content_type == 'post':
        from domain.moderacion.eventos import ContenidoAprobado
        from django.contrib.auth.models import User
        post = Post.objects.get(pk=evento.object_id)
        moderador = User.objects.get(pk=evento.moderador_id)
        verb = 'acteptat' if isinstance(evento, ContenidoAprobado) else 'Rebutjat'
        descripcion = post.text if isinstance(evento, ContenidoAprobado) else evento.motivo
        notify.send(moderador, recipient=post.autor, verb=verb,
                    action_object=post, description=descripcion, target=post.cela)


def peticioAcces(request):
    cela = get_cela(request)

    if not request.user.is_authenticated():
        return redirect('auth_login')

    #Recogemos los datos minimos relacionados con la cela
    datos = cela.personal.all()

    #Creamos el perfil de suario para agregarle las informaciones personales

    perfilusuari, created = UserProfile.objects.get_or_create(user=request.user,cela= cela)
    perfilusuari.estat = 'E'
    perfilusuari.save()

    if request.POST:
        for dato in datos:
            etq = request.POST.get("txt_"+str(dato)+"")
            if etq == '':
                #Devolver error de form
                pass
            else:
                e, created = Etiqueta.objects.get_or_create(cela = cela, nom = etq, tipologia = dato)
                UserInfo.objects.get_or_create(usr = perfilusuari, etq = e)




    return HttpResponse("has solicitat acces. Ara el moderador ha de acceptar la teva solicitud")


def moderacioPostView(request):

    ChekUsuariCellAdmin(request)
    cela = get_cela(request)
    posts = Post.objects.filter(cela = cela).exclude(moderacio='A').exclude(moderacio='R')

    #Recollim els checkbboxes dels post
    frm_modepost = request.POST.getlist('chk_post')
    #Recollim la acció a realizar
    acction =  request.POST.get('slc_modaction')
    if frm_modepost and acction:
        #només aceptem la acció 'A'(acceptar), o 'R'(rebutjar)
        if acction == 'A':
            estatmod = 'A'
        else: estatmod = 'R'
        #updatejem el estat de moderacio dels post
        for post_pk in frm_modepost:
            Post.objects.filter(pk=post_pk).update(moderacio = estatmod)
        notif_messages.add_message(request, notif_messages.INFO, "Moderació realitzada" , 'success')

    return render(request, "moderacio/mode_post.html", {'posts':posts})

#vista per a que el moderador modifiqui usuaris ja creats i aprovats previament
def usuaris_cela(request):

    ChekUsuariCellAdmin(request)
    cela = get_cela(request)
    usuaris = UserProfile.objects.filter(cela=cela)

    frm_users = request.POST.getlist('chk_usuaris')
    acction =  request.POST.get('slc_modaction')
    missatge= "Usuaris "
    if frm_users and acction:
        if acction == 'A':
            estatmod = 'A'
            missatge= missatge + " acceptats"
        elif acction == 'R':
            estatmod = 'R'
            missatge= missatge + " rebutjats"
        elif acction == 'T':
            estatmod = 'T'
            missatge= missatge + " marcats com troll"

        for user in frm_users:
            UserProfile.objects.filter(pk=user, cela=cela).update(estat = estatmod)

        notif_messages.add_message(request, notif_messages.INFO, missatge , 'success')

    return render(request, "moderacio/membres_cela.html",{'usuaris':usuaris})

#funció que comprova que el usuari loguejat sigui admin de la cela on es troba
def ChekUsuariCellAdmin(request):
    cela = get_cela(request)
    if request.user.is_authenticated():
        up = UserProfile.objects.filter(user=request.user)
        if request.user in cela.moderadors.all():
            return True
        else:
            notif_messages.add_message(request, notif_messages.INFO, "Te estamos observando espabilao" , 'success')
            return redirect( 'forum' )

#vista per a que el moderador accepti o rebutji nous ingressos d'usuari
def acceptar_usuari(request):
    ChekUsuariCellAdmin(request)
    cela = get_cela(request)
    usuaris = UserProfile.objects.filter(cela=cela, estat = 'E' )

    frm_users = request.POST.getlist('chk_usuaris')
    acction =  request.POST.get('slc_modaction')

    missatge= "Usuaris "
    if frm_users and acction:
        if acction == 'A':
            estatmod = 'A'
            missatge= missatge + " acceptats"
        else:
            estatmod = 'R'
            missatge= missatge + " rebutjats"
        for user in frm_users:
            UserProfile.objects.filter(pk=user, cela=cela).update(estat = estatmod)

        notif_messages.add_message(request, notif_messages.INFO, missatge , 'success')

    return render(request, "moderacio/solicitud_ingres.html",{'usuaris':usuaris})

from django_messages.models import Message
def missatge_cela(request):

    if request.POST:
        usuaris = UserProfile.objects.filter(cela= get_cela(request))
        for user in usuaris:
            Message.objects.create(subject=request.POST['asumpte'], body=request.POST['text'],
                                   sender= request.user, recipient= user.user)
        notif_messages.add_message(request, notif_messages.INFO, "Enviats Missatges a tota la xarxa", 'success')

    return render(request, "moderacio/missatgeriaCela.html", {} )