# -*- coding: utf-8 -*-
from django.shortcuts import render, redirect
from django.contrib import messages as notif_messages
from django.utils.datastructures import MultiValueDictKeyError

from xarxa.recurs.models import Recurs
from xarxa.etiqueta.models import Etiqueta
from xarxa.ficha.models import Ficha
from cela.models import get_cela
from xarxa.post.models import Post
from xarxa.recurs.forms import RecursForm


def recursview(request,pk):

    cela = get_cela(request)
    recurs = Recurs.objects.filter(pk=pk,cela= cela).exclude(moderacio='R').first()
    posts_relacionats = Post.objects.filter(recursos = recurs)
    return render(request, "recurs.html",{'recurs': recurs, 'posts_relacionats':posts_relacionats ,
                                          'posts_debat': recurs.post_debat})

def recursosview(request):

    cela = get_cela(request)
    recursos = Recurs.objects.filter(cela= cela).exclude(moderacio='R')

    return render(request, "recursos.html",{'recursos': recursos})


def zonarecurs(request):

    cela = get_cela(request)
    zona_recursos = Etiqueta.objects.filter(tipologia='M',cela= cela)
    # noti = {'text':"RecursView", 'type':"succes"}
    # etq = Etiqueta.objects.filter(tipologia='M', cela = cela)
    fiches = Ficha.objects.filter(cela = cela)

    zonas_context = Etiqueta.objects.filter(tipologia='Z')
    return render(request, "zonarecurs.html",{'zona_recursos': zona_recursos,
                                              'zonas_context':zonas_context, 'fiches':fiches})


def zonaview(request,pkzona):
    etq_zona = Etiqueta.objects.get(id = pkzona)
    recursos = Recurs.objects.filter(etiquetes=pkzona,cela= get_cela(request)).exclude(moderacio='R')
    return render(request, "zona.html",{'recursos': recursos, 'etq_zona':etq_zona})

def recursCreateView(request):
    idficha = request.REQUEST['ddl_ficha']
    ficha = Ficha.objects.get(pk=idficha)
    camposficha = ficha.campos.all()
    if not request.user.is_authenticated():
        return redirect('auth_login')
    cela = get_cela(request)
    formRecurs = RecursForm(request.POST or None, request=request)

    if formRecurs.is_valid():
        from django.db import transaction
        from aplicacion.casos_uso.crear_recurso_con_debate import CrearRecursoConDebateCasoDeUso
        from infraestructura.django.repositorios.mensaje_repo import DjangoMensajeRepository
        from infraestructura.django.repositorios.recurso_repo import DjangoRecursoRepository
        from infraestructura.django.repositorios.etiqueta_repo import DjangoEtiquetaRepository
        from infraestructura.eventos.dispatcher import EventDispatcher

        data = formRecurs.cleaned_data
        etqlist = request.POST.getlist('etiquetes', [])

        adjunto_path = None
        adjunto_file = request.FILES.get('adjunt')
        if adjunto_file:
            from django.core.files.storage import default_storage
            adjunto_path = default_storage.save(
                f'documents/{adjunto_file.name}', adjunto_file,
            )

        caso_uso = CrearRecursoConDebateCasoDeUso(
            mensaje_repo=DjangoMensajeRepository(),
            recurso_repo=DjangoRecursoRepository(),
            etiqueta_repo=DjangoEtiquetaRepository(),
            dispatcher=EventDispatcher(),
        )

        with transaction.atomic():
            caso_uso.ejecutar(
                descripcion=data['descripcio'],
                url=data['url'],
                entradilla=data['entradilla'],
                autor_id=request.user.pk,
                celda_id=cela.pk,
                adjunto_path=adjunto_path,
                etiqueta_nombres_o_ids=etqlist if etqlist else None,
            )

        notif_messages.add_message(request, notif_messages.INFO, "Has creat un nou recurs", 'success')

    return render(request, 'recurs/recurs_form.html',
                  {'formRecurs': formRecurs, 'request': request, 'fichas': camposficha})


