# Auditoría: Lógica Mal Ubicada en Views, Modelos y Templates

> **Estado:** snapshot del código al 2026-04-10
> **Propósito:** documentar el estado actual para guiar el refactor a arquitectura por capas (ver `arquitectura.md` § Arquitectura por Capas).
> **Vida útil:** este documento irá quedando obsoleto a medida que se refactorice. Cuando un foco se limpie, **eliminar la entrada correspondiente** en lugar de marcarla como hecha.

## Resumen Ejecutivo

| Métrica | Valor |
|---------|-------|
| Total de infracciones detectadas | 25+ |
| Archivos con severidad **crítica** | 3 |
| Archivos con severidad **alta** | 3 |
| Archivos con severidad **media** | 4 |
| Patrones duplicados identificados | 3 |

La deuda es **alta pero manejable**. El núcleo del problema es acoplamiento: views conocen detalles de ORM + servicios externos + reglas de dominio. Falta una capa intermedia.

## Severidad por Archivo

| Archivo | Severidad | Issues | Naturaleza |
|---------|-----------|--------|------------|
| `xarxa/post/views.py` | 🔴 **CRÍTICA** | 15 | Orquestación, emails, notificaciones, cascadas sin transacción |
| `xarxa/recurs/views.py` | 🔴 **CRÍTICA** | 8 | Creación en cascada Post+Recurs sin `transaction.atomic()` |
| `cela/moderacioViews.py` | 🔴 **CRÍTICA** | 6 | Moderación sin máquina de estados, validaciones débiles |
| `xarxa/usuari/views.py` | 🟠 **ALTA** | 8 | Queries complejas sin managers, lógica de suscripción |
| `xarxa/etiqueta/views.py` | 🟠 **ALTA** | 5 | Construcción de tesauro en Python, N queries |
| `xarxa/post/models.py` | 🟠 **ALTA** | — | Modelo "fat" con 4 responsabilidades |
| `xarxa/resums/views.py` | 🟡 **MEDIA** | 4 | Construcción de strings hardcoded |
| `xarxa/buscador/views.py` | 🟡 **MEDIA** | 2 | Queries `Q()` en vista sin manejo booleano |
| `cela/views.py` | 🟡 **MEDIA** | 3 | `send_mail` directo, creación de Temas |
| `xarxa/faq/views.py` | 🟢 BAJA | 1 | Solo uso repetido de `get_cela()` |

## Top 10 Violaciones Flagrantes

### 1. Orquestación en cascada sin transacción — CRÍTICA

**Ubicación:** `xarxa/post/views.py:165-200`

```python
rec, bool = Recurs.objects.get_or_create(cela=..., descripcio=..., url=...)
f.recursos.add(rec)
if bool:
    post_x = Post.objects.create(titol=rec.url, autor=request.user, ...)
    post_x.recursos.add(rec)
    rec.post_debat = post_x
rec.save()
```

**Problema:** Múltiples `.save()` implícitos en ruta crítica sin `@transaction.atomic`. Si falla el último paso, queda `Recurs` sin `post_debat` coherente.

**Destino refactor:** `aplicacion/casos_uso/crear_post_con_recursos.py`

---

### 2. Emails y notificaciones desde view — CRÍTICA

**Ubicación:** `xarxa/post/views.py:203-218`

```python
for usr in subscriptors:
    notify.send(f.autor, recipient=usr, verb='respost', ...)
    up = UserProfile.objects.filter(user=usr, cela=f.cela).exclude(mailConf='N').first()
    enviarMailPost(f, up.user.email)
```

**Problema:** La view conoce el dominio de notificaciones, el canal de email, y ejecuta un N+1 (una query por usuario suscrito).

**Destino refactor:**
- `infraestructura/notificaciones/NotificationService`
- `infraestructura/email/EmailService`
- Evento de dominio `PostCreado` cuyo handler dispara ambos servicios

---

### 3. Modelo `Post` con 4 responsabilidades — ALTA

**Ubicación:** `xarxa/post/models.py:98-107`

```python
def get_subscriptors(self):
    post = self.get_root_object()
    users = User.objects.filter(userprofile__subscripcions=post)
    users_cela = User.objects.filter(userprofile__tipusSubscripcio='T',
                                     userprofile__cela=self.cela)
    user_subscrits = []
    for user in users:
        user_subscrits.append(user)
    for user in users_cela:
        user_subscrits.append(user)
    return user_subscrits
```

**Problema:** Modelo mezcla navegación de árbol, scoring, suscriptores, participantes. Cuatro responsabilidades.

**Destino refactor:**
- `domain/mensaje/entidades.py` (entidad `Mensaje` pura)
- `domain/suscripcion/servicios.py` (`SuscripcionService`)
- `domain/ranking/servicios.py` (`RankingService`)

---

### 4. Signal con lógica de dominio — ALTA

**Ubicación:** `xarxa/post/models.py:138-154`

```python
def post_post_save(sender, instance, created, *args, **kwargs):
    if created==True:
        paidre = instance
        while paidre != None:
            paidre = paidre.pare
            if paidre:
                paidre.num_comments = paidre.num_comments + 1
                paidre.save()
```

**Problema:** Signal con loop de `.save()` subiendo el árbol. Es una regla de dominio, no una reacción a persistencia.

**Destino refactor:** Evento de dominio `PostCreado` con handler explícito `actualizar_num_comments_ancestros`.

---

### 5. Creación en cascada en recurs — CRÍTICA

**Ubicación:** `xarxa/recurs/views.py:62-82`

```python
post_x = Post.objects.create(titol=data['descripcio'], autor=request.user, ...)
try:
    rec = Recurs.objects.create(..., adjunt=request.FILES['adjunt'], post_debat=post_x)
except MultiValueDictKeyError:
    rec = Recurs.objects.create(..., post_debat=post_x)
post_x.recursos.add(rec)
post_x.save()
```

**Problema:** Sin `transaction.atomic()`. Además, usar `MultiValueDictKeyError` como control de flujo en lugar de `request.FILES.get('adjunt')`.

**Destino refactor:** `aplicacion/casos_uso/crear_recurso_con_debate.py`

---

### 6. Moderación sin máquina de estados — CRÍTICA

**Ubicación:** `cela/moderacioViews.py:20-49`

```python
def acceptarRebutjarPost(request, pkpost, action):
    post = Post.objects.get(pk=pkpost)
    if action == 'cancel':
        text_rebutg = request.POST.get('text') or None
        if text_rebutg:
            post.missModeracio.create(author=user, body=text_rebutg)
            post.moderacio = 'R'
        else:
            notif_messages.add_message(...)
    elif action == 'OK':
        post.moderacio = 'A'
    notify.send(request.user, recipient=post.autor, ...)
    post.save()
```

**Problema:** Asignación directa al campo `post.moderacio`. No hay validación de quién puede transicionar ni de qué estado a qué estado.

**Destino refactor:** `domain/moderacion/maquina_estados.py` con transiciones explícitas (`EnTramite → Aprobado`, `EnTramite → Rechazado`) y validación de rol.

---

### 7. Tesauro construido con N queries en Python — ALTA

**Ubicación:** `xarxa/etiqueta/views.py:28-42`

```python
sinonims = list(Tesauro.objects.filter(etq1=etiqueta, tipo='S').values_list(...)) + \
           list(Tesauro.objects.filter(etq2=etiqueta, tipo='S').values_list(...))
antonims = list(Tesauro.objects.filter(etq1=etiqueta, tipo='A').values_list(...)) + \
           list(Tesauro.objects.filter(etq2=etiqueta, tipo='A').values_list(...))
```

**Problema:** Una query por tipo de relación + construcción en Python. Debería ser un solo query con agrupación por tipo.

**Destino refactor:** `infraestructura/django/repositorios/EtiquetaRepository.obtener_relaciones_tesauro(etiqueta)` con un solo query agrupado.

---

### 8. Validación de suscripción débil — MEDIA

**Ubicación:** `xarxa/post/views.py:126-127`

```python
if (perfilusuari.tipusSubscripcio != 'X'):
    perfilusuari.subscriure(f.pk)
```

**Problema:** Sin idempotencia garantizada, sin validación de estado del perfil.

**Destino refactor:** `domain/suscripcion/servicios.py::suscribir_a_post(perfil, post)` con invariantes explícitos.

---

### 9. Queries N+1 en template — MEDIA

**Ubicación:** `xarxa/faq/templates/faq.html:5,16,25`

```html
{% if user in cela.moderadors.all %}
    {% for moderador in cela.moderadors.all %}
```

**Problema:** `cela.moderadors.all` ejecutado dos veces por render, sin `prefetch_related`.

**Destino refactor:** El caso de uso que prepara el contexto de la página hace el `prefetch_related` y pasa `is_moderator` como booleano calculado.

---

### 10. Lógica de negocio en `form_valid` — MEDIA

**Ubicación:** `cela/views.py:89-95`

```python
def form_valid(self, form):
    temas = form.data.getlist("temas")
    for nom_tema in temas:
        Tema.objects.get_or_create(nom=nom_tema)
    return super(celaCreateView, self).form_valid(form)
```

**Problema:** `get_or_create` en loop sin transacción. Lógica de creación de Tema en CreateView.

**Destino refactor:** `aplicacion/casos_uso/crear_celda.py`

---

## Patrones Duplicados

### Patrón A — Etiqueta Get-or-Create Loop (aparece en 8 sitios)

```python
for etiqueta in etqlist:
    try:
        objEtq = Etiqueta.objects.filter(pk=etiqueta, cela=cela).first()
    except ValueError:
        objEtq = None
    if not objEtq:
        objEtq = Etiqueta.objects.create(nom=etiqueta, cela=cela)
    f.etiquetes.add(objEtq)
```

**Ubicaciones:**
- `xarxa/post/views.py:132-145`
- `xarxa/post/views.py:39-49`
- `xarxa/recurs/views.py:88-102`
- `cela/moderacioViews.py:67-75`
- (4 más)

**Destino refactor:** `domain/etiqueta/servicios.py::obtener_o_crear_etiquetas(nombres, celda)`

---

### Patrón B — Voted List Construction (aparece en 5+ vistas)

```python
if not request.user.is_anonymous():
    voted = Vote.objects.filter(voter=request.user)
    voted = voted.values_list('post_id', flat=True)
else:
    voted = []
```

**Destino refactor:** Context processor `voted_posts_ids` o método en el caso de uso que prepara el contexto.

---

### Patrón C — `get_cela + UserProfile.get_or_create` (aparece en 15+ vistas)

```python
cela = get_cela(request)
perfilusuari, created = UserProfile.objects.get_or_create(user=request.user, cela=cela)
```

**Destino refactor:** Middleware `CeldaYPerfilMiddleware` que adjunta `request.celda` y `request.perfil_celda`.

---

## Antipatrones en Templates

### N+1 clásico en loops de posts

```html
{% for post in posts %}
    {% for etiqueta in post.etiquetes.all %}...{% endfor %}
    {% for recurs in post.recursos.all %}...{% endfor %}
{% endfor %}
```

**Ubicaciones:** `xarxa/post/templates/post_extended.html`, `xarxa/recurs/templates/recursos.html`

**Solución:** El caso de uso hace `prefetch_related('etiquetes', 'recursos')` al obtener los posts.

### Doble acceso a `.all()`

```html
{% if recurs.etiquetes.all.count > 0 %}
    {% for etiqueta in recurs.etiquetes.all %}
```

**Solución:** Usar `{% with etq=recurs.etiquetes.all %}` o pasar desde la vista como lista ya materializada.

### Verificación de permisos con query

```html
{% if user in cela.moderadors.all %}
```

**Solución:** Calcular `is_moderator` en el caso de uso y pasar como contexto.

## Modelo `Post` — Análisis de Responsabilidades

Métodos actuales mezclados en `xarxa/post/models.py`:

| Método | Responsabilidad | Destino refactor |
|--------|----------------|------------------|
| `get_root()`, `get_root_object()`, `as_tree()` | Navegación de árbol | `domain/mensaje/arbol.py` |
| `get_subscriptors()` | Gestión de suscripciones | `domain/suscripcion/servicios.py` |
| `set_rank()` | Cálculo de ranking | `domain/ranking/servicios.py` |
| `participants()` | Análisis de participación | `domain/mensaje/analisis.py` |

El modelo Django debería quedar reducido a **representación del estado persistente**. Las cuatro responsabilidades anteriores se extraen al dominio.

## Signals — Clasificación

| Signal | Acción | Veredicto |
|--------|--------|-----------|
| `post_post_save` | Incrementa `num_comments` en cascada | ❌ Convertir en evento de dominio |
| `cela_post_save` | Genera slug | ✅ OK, se queda |
| `etiqueta_post_save` | Genera slug | ✅ OK, se queda |
| `user_registered_callback` | Crea UserProfile | ⚠️ Mover a caso de uso `RegistrarUsuario` |

## Managers Faltantes

El único manager no trivial es `PostVoteCountManager` (anota votos). Faltan:

- `Post.objects.pendientes_moderacion(celda)`
- `Post.objects.aprobados_en_celda(celda)`
- `Post.objects.con_etiqueta(etiqueta)`
- `Post.objects.raiz_de_celda(celda)`
- `Recurs.objects.por_fase_celda(celda)`
- `Etiqueta.objects.por_tipologia(tipologia)`

Estos managers son la **implementación Django** de los métodos de los repositorios del dominio.

## Módulos Más Limpios

- `xarxa/faq/views.py` — CBV estándar, único problema menor.
- `xarxa/mapa/views.py` — demasiado pequeño para evaluar (9 líneas).

Usar estos como referencia de "lo que sí queremos" en el refactor.
