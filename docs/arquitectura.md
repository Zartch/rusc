# Arquitectura del Proyecto RUSC

## Stack

| Capa | Tecnología |
|------|-----------|
| Framework | Django 1.8.6 (Python) |
| Base de datos | SQLite3 (`db.sqlite3`) |
| Frontend | Django Templates (renderizado servidor) |
| Autenticación | django-allauth + Django auth |
| Notificaciones | django-notifications-hq |
| Mensajería | django-messages |
| Tablas/Filtros | django_tables2 + django_filter |
| Links OEmbed | micawber |
| Anti-spam | django-recaptcha |

## Estructura de Módulos

```
rusc/          ← configuración Django (settings, urls, wsgi, context_processors)
cela/          ← espacios colaborativos + moderación genérica
xarxa/
  post/        ← posts/debates con árbol de hilos y votación
  recurs/      ← recursos (archivos, enlaces, fichas)
  usuari/      ← perfiles de usuario y suscripciones
  etiqueta/    ← sistema de etiquetas con tesauro
  ficha/       ← plantillas de datos estructurados
  buscador/    ← búsqueda de contenido
  faq/         ← preguntas frecuentes
  mapa/        ← visualización geoespacial
  resums/      ← resúmenes agregados
  missatgeModeracio/ ← comentarios de moderación (genéricos)
linksMeta/     ← extracción de metadatos de URLs
media/         ← archivos subidos (documentos, avatares)
rerank.py      ← proceso background de recálculo de ranking
```

## Modelos Clave y Relaciones

### Cela (cela/models.py)
- Tipos: `P` Visible / `X` Invisible / `R` Supervisada
- Tiene: moderadors (M2M User), temas, personal (TipoEtiqueta)
- Todo el contenido tiene FK a Cela

### Post (xarxa/post/models.py)
- Árbol autorreferenciado vía `pare` (ForeignKey a self)
- Moderación: `E` En Trámite / `A` Aprobado / `R` Rechazado
- `rank_score`: calculado por `rerank.py` con algoritmo Hacker News
- Relaciones: autor (User), etiquetes (M2M), recursos (M2M), cela (FK)
- `num_comments`: desnormalizado, actualizado por señal `post_post_save`
- Manager especial `with_votes`: anota con Count('vote')

### UserProfile (xarxa/usuari/models.py)
- Unique together: `(cela, user)` — un perfil por usuario-cela
- Tipos suscripción: `T` Total / `S` Solo suscritos auto / `X` Solo suscritos manual
- Estado: `A` Acceptat / `E` En Trámite / `R` Rechazado / `T` Troll
- Etiquetas personales via tabla intermedia `UserInfo` (con campo `visible`)
- Creado automáticamente por señal `user_registered_callback`

### Recurs (xarxa/recurs/models.py)
- Puede ser: archivo adjunto (`adjunt`, máx 5 MB) o URL
- Campos `entradilla` (obligatorio) y `cuerpo`
- `post_debat`: FK al post donde se discute el recurso
- `datosFicha`: M2M a Etiqueta para metadatos estructurados

### Etiqueta (xarxa/etiqueta/models.py)
- Tipologías: S Sistema / M Moderación / Z AreaContexto / E Etiqueta / O Objeto / A Adjetivo / T Tiempo / L Lugar / P Profesión
- Tesauro ontológico via modelo `Tesauro`: relaciones J jerárquica / S sinónimos / A antónimos / B asociativa
- Slug generado automáticamente por señal `etiqueta_post_save`

### Ficha / CamposFicha (xarxa/ficha/models.py)
- Plantillas de datos estructurados por cela
- `CamposFicha`: campos con descripción, obligatoriedad y hint

### ModComment (cela/moderaciomodels.py)
- Comentario de moderación genérico (GenericRelation en Post y Recurs)

## Flujo de Datos Principal

```
Usuario → crea Post (estado E) → moderador aprueba (A) → visible en feed
                                                       → rerank.py recalcula rank_score cada 5s
Usuario → vota Post → Vote creado → rank_score actualizado
Usuario → sube Recurs (estado E) → moderador aprueba → asociado a etiquetas/ficha
```

## Context Processors Globales

Disponibles en todos los templates:
- `notifications_user`: notificaciones del usuario actual
- `perfil_usuari`: UserProfile del usuario actual
- `mapa_xarxa`: datos para el mapa
- `cela_context`: cela activa de la sesión
- `inbox` (django-messages): mensajes no leídos

## Proceso Background

`rerank.py` — debe ejecutarse como proceso separado:
```bash
nohup python -u rerank.py &
```
Recalcula `Post.rank_score` cada 5 segundos para todos los posts usando:
```
score = (votes - 1) / (age_hours + 2) ^ 1.2
```

## URLs de Entrada

| Prefijo | Módulo |
|---------|--------|
| `/` | Redirige a `/rusc/` |
| `/rusc/`, `/cela/` | Celas |
| `/forum/` | Posts |
| `/usuari/` | Perfiles |
| `/recurs/` | Recursos |
| `/etiqueta/` | Etiquetas |
| `/ficha/` | Fichas |
| `/busk/` | Buscador |
| `/faq/` | FAQ |
| `/resums/` | Resúmenes |
| `/mapa/` | Mapa |
| `/messages/` | Mensajería |
| `/inbox/notifications/` | Notificaciones |
| `/missatgeModeracio/` | Mensajes moderación |
| `/accounts/` | Auth (allauth) |
| `/admin/` | Admin Django |

---

## Arquitectura Objetivo (pendiente de implementar)

Lo de arriba describe el estado actual del código. Lo que sigue describe decisiones de diseño tomadas pero no implementadas. Es la arquitectura hacia la que debe evolucionar el proyecto.

### Ciclo de Vida de Celda

Se añadirá a `Cela` un campo `fase` con cinco valores:

| Código | Fase | Descripción |
|--------|------|-------------|
| `G` | Gestación | Solo iniciador/moderadores. Se define pregunta, contexto y datos verificables. Sin participación pública. |
| `A` | Apertura | Publicada. Exploración divergente: posts, recursos, etiquetas. |
| `C` | Consolidación | Foco en converger. Se escribe la primera versión del `DocumentoCelda` de tipo `estado`. |
| `Z` | Cerrada | Narrativa congelada. Posts nuevos no alteran la conclusión. |
| `R` | Reabierta | Vuelve a [C] cuando aparece evidencia nueva. |

**Transiciones**: decididas por moderadores. No hay lógica automática de promoción entre fases.

**Tipo de celda**: se añade un campo `tipo_celda` con valores `pregunta` / `problema`. No modifica la lógica de fases pero sí la UI y, potencialmente, las métricas de ranking dentro de la celda.

### Documento de Celda (nuevo primitivo)

Un primitivo nuevo `DocumentoCelda` sustituye al actual módulo `xarxa/resums/` y absorbe la función de "comunicación externa" y "onboarding interno".

**Campos principales:**
- `celda` — FK a Cela
- `tipo` — uno de:
  - `estado` — narrativa consensuada viva, versionada tipo wiki con historial de revisiones. Una sola por celda. Representa "lo que la celda ha concluido hasta ahora". Se publica en la portada.
  - `bitacora` — entradas cronológicas inmutables. Blog de avances y puntos interesantes. Muchas por celda.
  - `sintesis_temporal` — resúmenes periódicos (semanal, mensual, a petición). Muchas por celda.
  - `personalizado` — resúmenes generados para un usuario concreto (ej: "lo que te has perdido"). Privados.
- `titulo`
- `contenido` (con historial de revisiones cuando aplica)
- `autor_tipo` — `humano` / `llm` (trazabilidad obligatoria)
- `autor_usuario` — FK a User (nullable cuando autor_tipo=llm)
- `estado_moderacion` — propuesto / aprobado / rechazado
- `criterios_subconjunto` — JSON con los filtros que definen qué datos entran al resumen (rango de fechas, usuarios incluidos, etiquetas, etc.)
- `fecha_creacion`

**Flujo de generación:**
1. El moderador solicita un resumen de tipo X con criterios Y.
2. Un humano o un LLM genera una propuesta.
3. La propuesta queda en estado `propuesto`.
4. El moderador aprueba o rechaza.
5. Si aprueba, se publica (en portada si es `estado`, en el stream si es `bitacora`, etc.).

**Autoridad editorial:** sobre el `DocumentoCelda` de tipo `estado` (la narrativa canónica) la autoridad es siempre de los moderadores de la celda, aunque el borrador haya sido generado por un LLM. Los demás tipos también requieren aprobación pero tienen menor carga política.

### Moderación Configurable

Se añadirá una configuración por celda (y potencialmente global) que indica qué entidades pasan por el ciclo de moderación:

- `modera_posts` (default: true)
- `modera_recursos` (default: true)
- `modera_etiquetas` (default: false)
- `modera_documentos` (default: true)

El modelo `Etiqueta.moderacio` y similares se mantienen como están; lo que cambia es si el flujo los aplica o no según la configuración de la celda.

### Tesauro Automático por LLM

El modelo `Tesauro` existente se mantiene. Lo que cambia:

- Un proceso en background usa un LLM para **proponer** relaciones entre etiquetas (jerárquicas, sinónimas, antónimas, asociativas) a partir del uso real en la celda.
- Las relaciones propuestas tienen un flag `generado_por_llm`.
- Los usuarios/moderadores pueden corregirlas: sus ediciones tienen prioridad sobre las propuestas automáticas.
- El tesauro alimenta la búsqueda como ontología viva.

### Horizonte de Colapso Arquitectónico

Las 11 apps actuales deben colapsarse en **5 primitivos** + **4 servicios transversales** (ver `vision.md` § Primitivos Conceptuales). Esto no es una tarea a acometer ahora — es el norte al que mover cada refactor futuro.

Mapeo tentativo:

| Primitivo | Absorbe |
|-----------|---------|
| Celda | `cela/` |
| Mensaje | `xarxa/post/` + `django-messages` (mensajería privada como variante de visibilidad) |
| Recurso | `xarxa/recurs/` + `xarxa/ficha/` + `linksMeta/` |
| Documento de Celda | `xarxa/resums/` |
| Etiqueta | `xarxa/etiqueta/` |

| Servicio transversal | Absorbe |
|-----------|---------|
| Moderación | `xarxa/missatgeModeracio/` + `cela/moderaciomodels/` + flags por celda |
| Notificaciones | `django-notifications-hq` |
| Búsqueda | `xarxa/buscador/` + `xarxa/faq/` |
| Mapa de red | `xarxa/mapa/` |

El módulo `rerank.py` queda etiquetado como **experimental**; se decidirá su futuro al cerrar el diseño de cómo se ordenan los mensajes dentro de una celda según su fase del ciclo de vida.

---

## Arquitectura por Capas (DDD hexagonal)

Decisión: el proyecto se refactorizará a una arquitectura por cuatro capas siguiendo DDD hexagonal. Ver `docs/auditoria_logica_vistas.md` para el diagnóstico del estado actual que motiva este refactor.

**Por qué 4 capas y no 2:** el horizonte de migración de Django (Fase 5), la futura coexistencia con agentes LLM como canal de entrada alternativo (Fase 6), la presencia de invariantes reales en el dominio (máquina de estados de moderación, ciclo de vida de celda, aggregates) y la testabilidad del dominio sin tener que arrancar Django 1.8 justifican la inversión. Sin estas cuatro condiciones, 2 capas sería suficiente.

### Estructura objetivo

```
rusc/
├── domain/                        ← lógica de negocio pura, NO importa django.db
│   ├── celda/
│   │   ├── entidades.py           ← Pydantic BaseModel, invariantes en __init__/validators
│   │   ├── valor_objetos.py       ← FaseCelda (enum), TipoCelda, criterios de subconjunto
│   │   ├── eventos.py             ← CeldaAbierta, CeldaCerrada, FaseTransicionada
│   │   ├── repositorio.py         ← Protocol/ABC: ICeldaRepository
│   │   └── servicios.py           ← lógica de dominio que no pertenece a una entidad sola
│   ├── mensaje/
│   │   ├── entidades.py           ← Mensaje (unifica post, comentario, mensaje privado)
│   │   ├── arbol.py               ← navegación del árbol, extraído de Post.as_tree()
│   │   ├── eventos.py             ← MensajeCreado, MensajeModerado
│   │   └── repositorio.py
│   ├── recurso/
│   ├── documento_celda/
│   │   ├── entidades.py           ← DocumentoCelda con subtipos estado/bitacora/...
│   │   └── revisiones.py          ← historial tipo wiki para tipo "estado"
│   ├── etiqueta/
│   │   ├── entidades.py
│   │   ├── tesauro.py             ← relaciones ontológicas
│   │   └── repositorio.py
│   ├── moderacion/                ← servicio transversal
│   │   ├── maquina_estados.py     ← transiciones válidas: EnTramite → Aprobado/Rechazado
│   │   ├── politicas.py           ← quién puede transicionar qué según su rol
│   │   └── eventos.py             ← ContenidoAprobado, ContenidoRechazado
│   └── suscripcion/
│       └── servicios.py
│
├── aplicacion/                    ← casos de uso, orquestan el dominio
│   └── casos_uso/
│       ├── crear_post_con_recursos.py
│       ├── crear_recurso_con_debate.py
│       ├── moderar_contenido.py
│       ├── transicionar_fase_celda.py
│       ├── proponer_documento_celda.py
│       ├── aprobar_documento_celda.py
│       ├── generar_resumen_llm.py
│       └── ...
│
├── infraestructura/               ← implementaciones concretas, depende de frameworks
│   ├── django/
│   │   ├── modelos/               ← django.db.models (persistencia)
│   │   └── repositorios/          ← implementa los Protocols del dominio usando ORM
│   │       ├── celda_repo.py      ← DjangoCeldaRepository
│   │       ├── mensaje_repo.py
│   │       └── ...
│   ├── email/                     ← EmailService (wraps send_mail)
│   ├── notificaciones/            ← NotificationService (wraps django-notifications-hq)
│   ├── llm/                       ← LlmService para Fase 2.4 y 2.5
│   └── eventos/                   ← dispatcher de eventos de dominio
│
└── presentacion/                  ← delivery HTTP + plantillas
    ├── views/                     ← solo parsea request → llama caso de uso → renderiza
    ├── middleware/                ← CeldaYPerfilMiddleware, etc.
    ├── context_processors/        ← voted, current_cela, is_moderator
    └── templates/                 ← sin queries, sin lógica
```

### Principios aplicados

1. **Dependency inversion.** El dominio define interfaces (`Protocol` o `ABC`) para repositorios. La infraestructura las implementa con Django ORM. **El dominio nunca importa `django.db.models`**. Esto permite testear el dominio en milisegundos sin levantar Django, y sobrevivir la migración de Django 1.8 → 4.x intacto.

2. **Entidades como Pydantic `BaseModel`.** Las entidades del dominio son Pydantic, no dataclasses ni modelos Django. Razones:
   - Validación de invariantes gratuita en construcción.
   - Serialización/deserialización natural para integrarse con LLMs (Fase 2.5 y 6).
   - Tipos de los campos explícitos y verificables.
   - Los repositorios Django traducen entre `models.Model` ↔ `BaseModel` del dominio.

3. **Aggregates explícitos.** `Celda` es el aggregate root principal. Operaciones que cruzan entidades van por el aggregate: no existe `MensajeService.crear(celda_id, ...)` sino `celda.añadir_mensaje(...)` donde `celda` ha sido cargada por el repositorio como aggregate con sus invariantes.

4. **Transacciones explícitas en la capa de aplicación.** Los casos de uso son la frontera transaccional. Cada caso de uso abre `@transaction.atomic` al principio y cierra al final. Nunca en la view, nunca en el dominio.

5. **Tell, don't ask.** `celda.transicionar_a(Fase.CONSOLIDACION, por_usuario=moderador)` en lugar de `celda.fase = 'C'; celda.save()`. El método del dominio valida los invariantes (la transición es legal, el usuario tiene permiso) y lanza `FaseTransicionada` como evento de dominio.

6. **Domain events reemplazan signals con lógica.** El signal `post_post_save` que actualiza `num_comments` en el árbol pasa a ser `MensajeCreado` con handler explícito registrado. Los signals que solo generan slug o crean objetos triviales pueden quedarse.

7. **Single responsibility.** El modelo `Post` actual con 4 responsabilidades (árbol, ranking, suscripciones, participantes) se descompone en entidad `Mensaje` + servicios de dominio especializados. Ver `auditoria_logica_vistas.md` § Modelo Post — Análisis de Responsabilidades.

### Pragmatismo: lo que NO se abstrae

Para evitar ceremonia inútil:

- **Casos de uso triviales son passthroughs legítimos.** `ListarEtiquetasCasoDeUso` que solo llama a `repo.all()` es válido — existe para que el día que añadas caché o filtrado por permisos haya un único lugar donde hacerlo.
- **CRUD puro no necesita dominio rico.** Si una entidad es una bolsa de datos sin invariantes, su "entidad de dominio" puede ser prácticamente idéntica a su modelo Django. La separación sigue siendo útil por consistencia pero no hay que inventar lógica que no existe.
- **Signals de generación de slug, template tags presentacionales, context processors sin lógica** se quedan donde están. El refactor DDD es para la lógica de negocio, no para todo el código.

### Flujo de una petición HTTP (ejemplo: crear post con recursos)

```
1. [presentacion/views/post_view.py]
   - Recibe POST, valida formulario, extrae datos
   - Llama: CrearPostConRecursosCasoDeUso.ejecutar(datos, autor, celda_id)

2. [aplicacion/casos_uso/crear_post_con_recursos.py]
   - @transaction.atomic
   - Carga Celda (aggregate) vía ICeldaRepository
   - Valida fase de la celda (solo en Apertura/Consolidación se puede postear)
   - Crea entidades Mensaje y Recurso en memoria (Pydantic valida)
   - celda.añadir_mensaje(mensaje, recursos=[...])  ← invariantes del aggregate
   - Persiste vía repositorios
   - Publica evento MensajeCreado al dispatcher
   - Retorna DTO de resultado

3. [infraestructura/eventos] → handlers registrados de MensajeCreado
   - actualizar_num_comments_ancestros(...)
   - notificar_suscriptores(...) → usa NotificationService + EmailService

4. [presentacion/views/post_view.py]
   - Renderiza template con el DTO de resultado
```

Compárese con el estado actual (un solo método de view de 100+ líneas haciendo todo lo anterior sin transacción, descrito en `auditoria_logica_vistas.md`).

### Estrategia de refactor: Strangler Fig

No se reescribe todo de golpe. Se aplica el patrón Strangler Fig: la nueva arquitectura crece alrededor de la vieja, y cada caso de uso migrado adelgaza una view existente hasta dejarla vacía.

Orden recomendado (ver `roadmap.md` § Fase 2.0):

1. Crear la estructura de carpetas vacía + interfaces del dominio.
2. Migrar el primer caso de uso completo extremo a extremo: `CrearPostConRecursos`. Sirve como plantilla y valida la arquitectura.
3. Migrar `ModerarContenido` (máquina de estados) — es el que más disciplina aporta.
4. Deduplicar los tres patrones repetidos (etiqueta get-or-create, voted list, get_cela+perfil).
5. Continuar caso de uso por caso de uso siguiendo la severidad de la auditoría.

Durante el refactor, las dos arquitecturas coexisten. Una view puede seguir teniendo código viejo mientras otra ya llama al caso de uso. El objetivo es que cada commit deje el sistema funcionando.
