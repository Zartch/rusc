# -*- coding: utf-8 -*-
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages as notif_messages
from django.forms.formsets import BaseFormSet
from django.forms.formsets import formset_factory
from notifications import notify

from xarxa.post.models import  Post
from xarxa.etiqueta.models import Etiqueta
from cela.models import get_cela
from xarxa.post.forms import postForm, VoteForm
from xarxa.etiqueta.forms import etiquetaForm, newEtiquetaForm
from xarxa.usuari.models import UserProfile
from xarxa.recurs.forms import RecursForm
from xarxa.recurs.models import Recurs


def forum(request):
    #ToDo https://docs.djangoproject.com/en/1.8/topics/http/middleware/
    cela= get_cela(request)
    formEtqs = newEtiquetaForm(request.POST or None, request= request)
    #Filtrem els posts a aparèixer i utilitzem el manager pq afegeixi la columna on es dona el nºtotal de vots
    posts = Post.with_votes.get_queryset().filter(pare=None, cela = cela.pk).exclude(moderacio='R') #.filter(recurs=None).order_by('-rank_score')
    #Generem la queryset on es recullen tots els vots del passat i la tornem llistat de nombres
    #això ens serveix per saber si l'usuari ha votat abans o no al post en concret
    if not request.user.is_anonymous():
        voted = Vote.objects.filter(voter=request.user)
        voted = voted.values_list('post_id', flat=True)
    else:
        voted= []
    #formulari per a afegir etiquetes a qualsevol post encara que no sigui propi
    if formEtqs.is_valid():
        etqlist = request.POST.getlist('etiquetes', 0)
        pstlist = request.POST.getlist('post', 0)
        #le añadimos los tags al objeto una vez salvado
        if type(etqlist) is list:
            if len(etqlist) > 0:
                #Los tags que ya estaban en DB
                for etiqueta in etqlist:
                    try:
                        objEtq = Etiqueta.objects.filter(pk=etiqueta,cela=cela).first()
                    except ValueError:
                        objEtq = None
                    #afegim la seguent comprovacio pq si l'etiqueta valia com a pk (...si era un numero) petaba
                    if not objEtq:
                    #creem etiqueta y la afegim al recurs
                        objEtq = Etiqueta.objects.create(nom= etiqueta,cela=cela)
                    objPst = Post.objects.filter(pk=pstlist[0],cela=cela).first()
                    objPst.etiquetes.add(objEtq)
        formEtqs.data.clear()

    return render(request, "forum.html", {'posts': posts,'formEtqs': formEtqs, 'voted':voted })

def postView(request, pkpost):
    # comentaris = Post.objects.filter(post = pkpost, pare = None)
    cela= get_cela(request)
    post = Post.with_votes.get_queryset().filter(pk=pkpost).exclude( moderacio='R').first()
    root = post.get_root_object()
    if not request.user.is_anonymous():
        voted = Vote.objects.filter(voter=request.user)
        voted = voted.values_list('post_id', flat=True)
    else:
        voted= []


    return render(request, "post.html", {'post': post,'voted':voted, 'root':root})


def postCreateView(request, pk=None):
    if not request.user.is_authenticated():
        return redirect('auth_login')

    cela = get_cela(request)
    perfilusuari, created = UserProfile.objects.get_or_create(user=request.user, cela=cela)

    titol = ""
    reply_root = []
    etiquetes = []

    if pk:
        re = "Re:"
        reply = get_object_or_404(Post, pk=pk)
        titol = re + reply.titol
        etiquetes = reply.etiquetes.values_list('pk', flat=True).all()
        reply_rootid = reply.get_root()
        reply_root = Post.objects.filter(pk=reply_rootid)

    formPost = postForm(request.POST or None, initial={'titol': titol, 'etiquetes': etiquetes}, request=request)
    formEtiqueta = etiquetaForm(request.POST or None)
    RecursFormSet = formset_factory(RecursForm, formset=BaseFormSet)

    if formPost.is_valid():
        from django.db import transaction
        from aplicacion.casos_uso.crear_post_con_recursos import CrearPostConRecursosCasoDeUso
        from infraestructura.django.repositorios.mensaje_repo import DjangoMensajeRepository
        from infraestructura.django.repositorios.recurso_repo import DjangoRecursoRepository
        from infraestructura.django.repositorios.etiqueta_repo import DjangoEtiquetaRepository
        from infraestructura.eventos.dispatcher import EventDispatcher
        from domain.mensaje.eventos import MensajeCreado

        dispatcher = EventDispatcher()
        dispatcher.registrar(MensajeCreado, _handler_notificar_suscriptores)

        caso_uso = CrearPostConRecursosCasoDeUso(
            mensaje_repo=DjangoMensajeRepository(),
            recurso_repo=DjangoRecursoRepository(),
            etiqueta_repo=DjangoEtiquetaRepository(),
            dispatcher=dispatcher,
        )

        etqlist = request.POST.getlist('etiquetes', [])
        recurs_formset = RecursFormSet(request.POST)
        recursos_data = []
        for recurs_form in recurs_formset:
            if recurs_form.is_valid():
                url = recurs_form.cleaned_data.get('url', '')
                descripcion = recurs_form.cleaned_data.get('descripcio', '')
                if url:
                    recursos_data.append({'url': url.strip(), 'descripcion': descripcion.strip()})

        with transaction.atomic():
            resultado = caso_uso.ejecutar(
                titulo=formPost.cleaned_data['titol'],
                texto=formPost.cleaned_data['text'],
                autor_id=request.user.pk,
                celda_id=cela.pk,
                padre_id=pk,
                etiqueta_nombres_o_ids=etqlist if etqlist else None,
                recursos=recursos_data if recursos_data else None,
            )

        if perfilusuari.tipusSubscripcio != 'X':
            perfilusuari.subscriure(resultado.mensaje_id)

        notif_messages.add_message(request, notif_messages.INFO, "Has creat un nou post", 'success')

        if not pk:
            return redirect('/forum/post/' + str(resultado.mensaje_id))
        else:
            R = Recurs.objects.filter(post_debat=reply_rootid)
            if R.count() > 0:
                return redirect('/recurs/' + str(R.first().pk))
            else:
                return redirect('/forum/post/' + str(reply_rootid))

    if pk is None:
        pk = 0
    etqs = {}
    etiquetas = Etiqueta.objects.filter(cela=cela)
    for etq in etiquetas:
        etqs[etq.nom] = etq.pk

    return render(request, 'post/post_form.html',
                  {'id_pare': int(pk), 'reply_root': reply_root, 'formPost': formPost,
                   'formEtiqueta': formEtiqueta, 'recurs_formset': RecursFormSet, 'etiquetas': etqs})


def _handler_notificar_suscriptores(evento):
    """Handler de MensajeCreado — notifica suscriptores via notify + email."""
    post = Post.objects.get(pk=evento.mensaje_id)
    verbn = 'creat' if evento.es_raiz else 'respost'
    subscriptors = set(post.get_subscriptors())
    for usr in subscriptors:
        notify.send(post.autor, recipient=usr, verb=verbn, action_object=post,
                    description=post.titol + '  (' + str(post.etiquetes.all()) + ')', target=post.cela)
        up = UserProfile.objects.filter(user=usr, cela=post.cela).exclude(mailConf='N').first()
        if up:
            enviarMailPost(post, up.user.email)




#enviament únic del mail a un usuari concret (notificacio mail)
from django.core.mail import send_mail
def enviarMailPost(post,user):
    #Todo Añadir las cabeceras a los mails para que los mails creen los arboles correctamente
    #Todo Modificar sistema para que se pueda responder desde el mail

    send_mail(post.titol, "DE: "+ str(post.autor) + " <br /> '\n' " +post.text, 'RUSC@example.com',  [user] , fail_silently=True)



#els seguents 3 objectes són cridats des de Ajax per a actualitzar la imatge de upvote/downvote

from django.http import HttpResponse
import json
from django.views.generic.edit import FormView
from xarxa.post.models import Vote

class JSONFormMixin(object):
    def create_response(self, vdict=dict(), valid_form=True):
        response = HttpResponse(json.dumps(vdict), content_type='application/json')
        response.status = 200 if valid_form else 500
        return response



class VoteFormBaseView(FormView):
    form_class = VoteForm


    def create_response(self, vdict=dict(), valid_form=True):
        response = HttpResponse(json.dumps(vdict))
        response.status = 200 if valid_form else 500
        return response

    def form_valid(self, form):
        post = get_object_or_404(Post, pk=form.data["post"])
        user = self.request.user
        prev_votes = Vote.objects.filter(voter=user, post=post)
        has_voted = (len(prev_votes) > 0)


        ret = {"success": 1}
        if not has_voted:
            # add vote
            v = Vote.objects.create(voter=user, post=post)
            ret["voteobj"] = v.id
        else:
            # delete vote
            prev_votes[0].delete()
            ret["unvoted"] = 1
        return self.create_response(ret, True)


    def form_invalid(self, form):
        ret = {"success": 0, "form_errors": form.errors }
        return self.create_response(ret, False)

class VoteFormView(JSONFormMixin, VoteFormBaseView):
    pass

def get_reel_etq(etq):
    return Post.objects.filter(etiquetes= etq)


