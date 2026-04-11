# Módulo: xarxa/post/views.py

## Propósito
Gestiona la creación, visualización y votación de posts/debates.

## Modelos involucrados
- `Post` (xarxa/post/models.py) — árbol de hilos autorreferenciado via `pare` (FK self), campos: titol (max 40), text, autor, cela, moderacio (E/A/R), rank_score, num_comments, recursos (M2M), etiquetes (M2M)
- `Vote` (xarxa/post/models.py) — voter (FK User), post (FK Post)
- `Recurs` (xarxa/recurs/models.py) — url, descripcio, adjunt, post_debat (FK Post)
- `Etiqueta` (xarxa/etiqueta/models.py) — nom, tipologia, cela
- `UserProfile` (xarxa/usuari/models.py) — suscripciones, tipo suscripción

## Vistas

| Vista | URL pattern | Qué hace | Permisos |
|-------|------------|----------|----------|
| `forum` | `/forum/` | Lista posts raíz de la cela (excluye rechazados). Permite añadir etiquetas a posts existentes. Construye lista voted para UI. | Ninguno |
| `postView` | `/forum/post/<pkpost>/` | Muestra un post con su árbol de hilos. Construye lista voted. | Ninguno |
| `postCreateView` | `/forum/post/crear/` o `/forum/post/<pk>/responder/` | Crea post nuevo o respuesta. Gestiona: etiquetas (get-or-create loop), recursos (formset con get_or_create de Recurs + creación de Post debate), suscripción automática, notificaciones (notify + email). Sin transaction.atomic. | Login requerido |
| `VoteFormView` | `/forum/vote/` (AJAX) | Toggle de voto: crea Vote si no existe, elimina si ya votó. | Login implícito |

## Forms
- `postForm` — campos: titol, text, etiquetes (M2M autocomplete)
- `VoteForm` — campo: post (pk)
- `RecursForm` — campos: url, descripcio, etiquetes

## Problemas detectados
- `postCreateView`: orquestación en cascada sin transacción (165-200). Si falla creación de Recurs, queda Post sin recurso asociado.
- Emails y notificaciones disparados desde la view (203-218): N+1 por suscriptor.
- Patrón etiqueta get-or-create duplicado (132-145, 39-49).
- Patrón voted list duplicado (26-30, 59-63).
- Patrón get_cela + UserProfile.get_or_create repetido.

## Decisiones de diseño no obvias
- `Post.with_votes` es un manager custom que anota `votes=Count('vote')`. Se usa en forum y postView.
- `enviarMailPost` usa fail_silently=True — los errores de email se tragan.
- Si un post es respuesta a un recurso, el redirect va a la página del recurso, no del post.
- Signal `post_post_save` incrementa num_comments en cascada subiendo el árbol — se reemplazará por evento de dominio en Task 8.
