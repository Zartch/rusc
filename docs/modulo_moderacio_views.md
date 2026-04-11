# Módulo: cela/moderacioViews.py

## Propósito
Gestiona la moderación de posts, recursos, usuarios y mensajes a la cela.

## Modelos involucrados
- `Post` (xarxa/post/models.py) — campo `moderacio` con valores E/A/R
- `Recurs` (xarxa/recurs/models.py) — campo `moderacio` con valores E/A/R
- `Etiqueta` (xarxa/etiqueta/models.py) — campo `moderacio` con valores E/A/R
- `UserProfile` (xarxa/usuari/models.py) — campo `estat` con valores A/E/R/T
- `ModComment` (xarxa/missatgeModeracio/models.py) — comentarios genéricos de moderación

## Vistas

| Vista | URL pattern | Qué hace | Permisos |
|-------|------------|----------|----------|
| `acceptarRebutjarPost` | `/moderacio/post/<pkpost>/<action>/` | Aprueba (action=OK) o rechaza (action=cancel) un post. Si rechaza, exige texto de explicación vía ModComment. Envía notificación al autor. | Ninguno explícito (bug: debería verificar moderador) |
| `moderacioPostView` | `/moderacio/posts/` | Lista posts pendientes (excluye A y R). Permite aprobar/rechazar en lote via checkboxes. | `ChekUsuariCellAdmin` |
| `peticioAcces` | `/moderacio/peticio/` | Crea UserProfile con estat=E y guarda datos personales como etiquetas UserInfo. | Login requerido |
| `usuaris_cela` | `/moderacio/usuaris/` | Lista y modifica estado de usuarios (A/R/T). | `ChekUsuariCellAdmin` |
| `acceptar_usuari` | `/moderacio/acceptar/` | Lista solicitudes pendientes (estat=E), permite aprobar/rechazar. | `ChekUsuariCellAdmin` |
| `missatge_cela` | `/moderacio/missatge/` | Envía mensaje privado a todos los usuarios de la cela. | Ninguno explícito |

## Problemas detectados
- `acceptarRebutjarPost`: asignación directa `post.moderacio = 'R'` sin validar transición ni permisos.
- `moderacioPostView`: update en lote sin transacción, sin notificación al autor.
- `ChekUsuariCellAdmin`: retorna redirect pero la view no lo usa (el return se ignora).
- No hay moderación de Recurs ni Etiqueta en las vistas (solo Post y User).

## Decisiones de diseño no obvias
- ModComment usa GenericRelation, lo que permite adjuntar comentarios de moderación a cualquier modelo.
- `ChekUsuariCellAdmin` es una función helper, no un decorator ni middleware.
