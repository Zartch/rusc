# Fase 2.0 — Refactor a Arquitectura por Capas (Strangler Fig)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establecer la arquitectura DDD hexagonal de 4 capas y migrar los 3 casos de uso críticos, cumpliendo el criterio de salida de F2.0.

**Architecture:** Strangler Fig — la arquitectura nueva crece alrededor de la vieja. Cada caso de uso migrado adelgaza una view existente. Las dos arquitecturas coexisten; cada commit deja el sistema funcionando. Entidades de dominio en Pydantic BaseModel, repositorios Django como adapters, eventos de dominio reemplazan signals con lógica.

**Tech Stack:** Django 1.8.6, Python 3.10, Pydantic 2.12, SQLite3, pytest (sin Django para tests de dominio)

---

## Estructura de archivos

### Archivos a crear (Bloque A — infraestructura DDD)

| Archivo | Responsabilidad |
|---------|----------------|
| `domain/__init__.py` | Paquete raíz del dominio |
| `domain/moderacion/__init__.py` | Paquete moderación |
| `domain/moderacion/estados.py` | Enum `EstadoModeracion` + transiciones válidas |
| `domain/moderacion/maquina_estados.py` | Función `transicionar()` con validación |
| `domain/moderacion/eventos.py` | `ContenidoAprobado`, `ContenidoRechazado` |
| `domain/mensaje/__init__.py` | Paquete mensaje |
| `domain/mensaje/entidades.py` | Entidad `Mensaje` (Pydantic) |
| `domain/mensaje/repositorio.py` | Protocol `IMensajeRepository` |
| `domain/mensaje/eventos.py` | `MensajeCreado` |
| `domain/recurso/__init__.py` | Paquete recurso |
| `domain/recurso/entidades.py` | Entidad `Recurso` (Pydantic) |
| `domain/recurso/repositorio.py` | Protocol `IRecursoRepository` |
| `domain/etiqueta/__init__.py` | Paquete etiqueta |
| `domain/etiqueta/servicios.py` | `obtener_o_crear_etiquetas()` |
| `domain/etiqueta/repositorio.py` | Protocol `IEtiquetaRepository` |
| `domain/eventos/__init__.py` | Paquete de eventos base |
| `domain/eventos/base.py` | Clase base `DomainEvent` |
| `aplicacion/__init__.py` | Paquete aplicación |
| `aplicacion/casos_uso/__init__.py` | Paquete casos de uso |
| `aplicacion/casos_uso/crear_post_con_recursos.py` | Caso de uso plantilla |
| `aplicacion/casos_uso/moderar_contenido.py` | Caso de uso moderación |
| `aplicacion/casos_uso/crear_recurso_con_debate.py` | Caso de uso recurso |
| `infraestructura/__init__.py` | Paquete infraestructura |
| `infraestructura/django/__init__.py` | Paquete Django adapters |
| `infraestructura/django/repositorios/__init__.py` | Paquete repositorios |
| `infraestructura/django/repositorios/mensaje_repo.py` | `DjangoMensajeRepository` |
| `infraestructura/django/repositorios/recurso_repo.py` | `DjangoRecursoRepository` |
| `infraestructura/django/repositorios/etiqueta_repo.py` | `DjangoEtiquetaRepository` |
| `infraestructura/eventos/dispatcher.py` | `EventDispatcher` — registro y dispatch de handlers |
| `presentacion/__init__.py` | Paquete presentación |
| `presentacion/middleware/__init__.py` | Paquete middleware |
| `presentacion/middleware/celda_perfil.py` | `CeldaYPerfilMiddleware` |
| `presentacion/context_processors/__init__.py` | Paquete context processors |
| `presentacion/context_processors/voted.py` | `voted_posts_ids()` |

### Archivos a crear (tests)

| Archivo | Responsabilidad |
|---------|----------------|
| `tests/__init__.py` | Paquete tests |
| `tests/domain/__init__.py` | Paquete tests dominio |
| `tests/domain/test_moderacion.py` | Tests máquina de estados |
| `tests/domain/test_mensaje.py` | Tests entidad Mensaje |
| `tests/domain/test_recurso.py` | Tests entidad Recurso |
| `tests/domain/test_etiqueta_service.py` | Tests servicio etiquetas |
| `tests/domain/test_eventos.py` | Tests dispatcher de eventos |
| `tests/aplicacion/__init__.py` | Paquete tests aplicación |
| `tests/aplicacion/test_crear_post.py` | Tests caso de uso crear post |
| `tests/aplicacion/test_moderar.py` | Tests caso de uso moderar |
| `tests/aplicacion/test_crear_recurso.py` | Tests caso de uso crear recurso |

### Archivos a modificar (Bloque B — migraciones)

| Archivo | Cambio |
|---------|--------|
| `xarxa/post/views.py` | `postCreateView` → delegar a `CrearPostConRecursosCasoDeUso` |
| `xarxa/recurs/views.py` | `recursCreateView` → delegar a `CrearRecursoConDebateCasoDeUso` |
| `cela/moderacioViews.py` | `acceptarRebutjarPost` → delegar a `ModerarContenidoCasoDeUso` |
| `xarxa/post/models.py` | Eliminar signal `post_post_save`, registrar handler de evento |
| `rusc/settings.py` | Añadir middleware `CeldaYPerfilMiddleware` |
| `rusc/context_processors.py` | Añadir `voted_posts_ids` |

### Archivos de documentación

| Archivo | Contenido |
|---------|-----------|
| `docs/modulo_post_views.md` | Doc de `xarxa/post/views.py` antes de migración |
| `docs/modulo_recurs_views.md` | Doc de `xarxa/recurs/views.py` antes de migración |
| `docs/modulo_moderacio_views.md` | Doc de `cela/moderacioViews.py` antes de migración |

---

## Dependencias entre tareas

```
Task 1 (estructura + eventos base)
  ├─→ Task 2 (máquina estados moderación)
  ├─→ Task 3 (entidades Mensaje + Recurso)
  │     └─→ Task 5 (caso uso CrearPostConRecursos)
  │           └─→ Task 7 (migrar postCreateView)
  ├─→ Task 4 (repositorios Django)
  │     └─→ Task 5
  │     └─→ Task 6 (caso uso ModerarContenido)
  │           └─→ Task 8 (migrar moderacioViews)
  │     └─→ Task 9 (caso uso CrearRecursoConDebate)
  │           └─→ Task 10 (migrar recursCreateView)
  └─→ Task 11 (deduplicar patrones: middleware + context processor + etiqueta service)

[SECUENCIAL]: Tasks 1 → 2, 1 → 3, 1 → 4 (dependen de la estructura base)
[PARALELO]: Tasks 2, 3, 4 (independientes entre sí tras Task 1)
[PARALELO]: Tasks 5, 6 (independientes entre sí tras Tasks 2-4)
[PARALELO]: Tasks 7, 8, 9, 10, 11 (independientes entre sí tras sus dependencias)
```

---

## Task 1: Estructura de carpetas + eventos de dominio base

**Files:**
- Create: `domain/__init__.py`, `domain/eventos/__init__.py`, `domain/eventos/base.py`
- Create: `domain/moderacion/__init__.py`, `domain/mensaje/__init__.py`, `domain/recurso/__init__.py`, `domain/etiqueta/__init__.py`
- Create: `aplicacion/__init__.py`, `aplicacion/casos_uso/__init__.py`
- Create: `infraestructura/__init__.py`, `infraestructura/django/__init__.py`, `infraestructura/django/repositorios/__init__.py`
- Create: `infraestructura/eventos/dispatcher.py`
- Create: `presentacion/__init__.py`, `presentacion/middleware/__init__.py`, `presentacion/context_processors/__init__.py`
- Create: `tests/__init__.py`, `tests/domain/__init__.py`, `tests/aplicacion/__init__.py`
- Test: `tests/domain/test_eventos.py`

- [ ] **Step 1: Escribir el test del dispatcher de eventos**

```python
# tests/domain/test_eventos.py
from domain.eventos.base import DomainEvent
from infraestructura.eventos.dispatcher import EventDispatcher


class FakeEvent(DomainEvent):
    dato: str


def test_dispatcher_registra_y_ejecuta_handler():
    resultados = []

    def handler(evento: FakeEvent):
        resultados.append(evento.dato)

    dispatcher = EventDispatcher()
    dispatcher.registrar(FakeEvent, handler)
    dispatcher.publicar(FakeEvent(dato='hola'))

    assert resultados == ['hola']


def test_dispatcher_sin_handlers_no_falla():
    dispatcher = EventDispatcher()
    dispatcher.publicar(FakeEvent(dato='nada'))


def test_dispatcher_multiples_handlers():
    resultados = []

    dispatcher = EventDispatcher()
    dispatcher.registrar(FakeEvent, lambda e: resultados.append('a'))
    dispatcher.registrar(FakeEvent, lambda e: resultados.append('b'))
    dispatcher.publicar(FakeEvent(dato='x'))

    assert resultados == ['a', 'b']
```

- [ ] **Step 2: Ejecutar test para verificar que falla**

Run: `python -m pytest tests/domain/test_eventos.py -v`
Expected: FAIL con `ModuleNotFoundError: No module named 'domain'`

- [ ] **Step 3: Crear la estructura de carpetas vacías**

Crear todos los `__init__.py` vacíos:

```
domain/__init__.py
domain/eventos/__init__.py
domain/moderacion/__init__.py
domain/mensaje/__init__.py
domain/recurso/__init__.py
domain/etiqueta/__init__.py
aplicacion/__init__.py
aplicacion/casos_uso/__init__.py
infraestructura/__init__.py
infraestructura/django/__init__.py
infraestructura/django/repositorios/__init__.py
infraestructura/eventos/__init__.py
presentacion/__init__.py
presentacion/middleware/__init__.py
presentacion/context_processors/__init__.py
tests/__init__.py
tests/domain/__init__.py
tests/aplicacion/__init__.py
```

Todos vacíos excepto los que se crean en el siguiente paso.

- [ ] **Step 4: Implementar DomainEvent base y EventDispatcher**

```python
# domain/eventos/base.py
from pydantic import BaseModel


class DomainEvent(BaseModel):
    """Clase base para todos los eventos de dominio."""
    class Config:
        frozen = True
```

```python
# infraestructura/eventos/__init__.py
# vacío
```

```python
# infraestructura/eventos/dispatcher.py
from collections import defaultdict
from typing import Callable, Type

from domain.eventos.base import DomainEvent


class EventDispatcher:
    def __init__(self):
        self._handlers: dict[Type[DomainEvent], list[Callable]] = defaultdict(list)

    def registrar(self, tipo_evento: Type[DomainEvent], handler: Callable) -> None:
        self._handlers[tipo_evento].append(handler)

    def publicar(self, evento: DomainEvent) -> None:
        for handler in self._handlers[type(evento)]:
            handler(evento)
```

- [ ] **Step 5: Ejecutar test para verificar que pasa**

Run: `python -m pytest tests/domain/test_eventos.py -v`
Expected: 3 tests PASS

- [ ] **Step 6: Commit**

```bash
git add domain/ aplicacion/ infraestructura/ presentacion/ tests/domain/test_eventos.py tests/__init__.py tests/domain/__init__.py tests/aplicacion/__init__.py
git commit -m "feat(ddd): create 4-layer folder structure and domain event dispatcher"
```

---

## Task 2: Máquina de estados de moderación

**Files:**
- Create: `domain/moderacion/estados.py`
- Create: `domain/moderacion/maquina_estados.py`
- Create: `domain/moderacion/eventos.py`
- Test: `tests/domain/test_moderacion.py`
- Doc: `docs/modulo_moderacio_views.md`

- [ ] **Step 1: Documentar el módulo actual de moderación**

Crear `docs/modulo_moderacio_views.md`:

```markdown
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
```

- [ ] **Step 2: Escribir los tests de la máquina de estados**

```python
# tests/domain/test_moderacion.py
import pytest
from domain.moderacion.estados import EstadoModeracion
from domain.moderacion.maquina_estados import transicionar, TransicionInvalida


def test_en_tramite_a_aprobado():
    nuevo = transicionar(EstadoModeracion.EN_TRAMITE, EstadoModeracion.APROBADO)
    assert nuevo == EstadoModeracion.APROBADO


def test_en_tramite_a_rechazado():
    nuevo = transicionar(EstadoModeracion.EN_TRAMITE, EstadoModeracion.RECHAZADO)
    assert nuevo == EstadoModeracion.RECHAZADO


def test_aprobado_a_rechazado_invalido():
    with pytest.raises(TransicionInvalida):
        transicionar(EstadoModeracion.APROBADO, EstadoModeracion.RECHAZADO)


def test_rechazado_a_aprobado_invalido():
    with pytest.raises(TransicionInvalida):
        transicionar(EstadoModeracion.RECHAZADO, EstadoModeracion.APROBADO)


def test_en_tramite_a_en_tramite_invalido():
    with pytest.raises(TransicionInvalida):
        transicionar(EstadoModeracion.EN_TRAMITE, EstadoModeracion.EN_TRAMITE)


def test_aprobado_a_aprobado_invalido():
    with pytest.raises(TransicionInvalida):
        transicionar(EstadoModeracion.APROBADO, EstadoModeracion.APROBADO)
```

- [ ] **Step 3: Ejecutar test para verificar que falla**

Run: `python -m pytest tests/domain/test_moderacion.py -v`
Expected: FAIL con `ModuleNotFoundError: No module named 'domain.moderacion.estados'`

- [ ] **Step 4: Implementar estados y máquina de estados**

```python
# domain/moderacion/estados.py
from enum import Enum


class EstadoModeracion(str, Enum):
    EN_TRAMITE = 'E'
    APROBADO = 'A'
    RECHAZADO = 'R'
```

```python
# domain/moderacion/maquina_estados.py
from domain.moderacion.estados import EstadoModeracion

TRANSICIONES_VALIDAS: dict[EstadoModeracion, set[EstadoModeracion]] = {
    EstadoModeracion.EN_TRAMITE: {EstadoModeracion.APROBADO, EstadoModeracion.RECHAZADO},
    EstadoModeracion.APROBADO: set(),
    EstadoModeracion.RECHAZADO: set(),
}


class TransicionInvalida(Exception):
    def __init__(self, origen: EstadoModeracion, destino: EstadoModeracion):
        super().__init__(f'Transición inválida: {origen.value} → {destino.value}')
        self.origen = origen
        self.destino = destino


def transicionar(actual: EstadoModeracion, nuevo: EstadoModeracion) -> EstadoModeracion:
    if nuevo not in TRANSICIONES_VALIDAS[actual]:
        raise TransicionInvalida(actual, nuevo)
    return nuevo
```

```python
# domain/moderacion/eventos.py
from domain.eventos.base import DomainEvent


class ContenidoAprobado(DomainEvent):
    content_type: str  # 'post', 'recurs', 'etiqueta'
    object_id: int
    moderador_id: int


class ContenidoRechazado(DomainEvent):
    content_type: str
    object_id: int
    moderador_id: int
    motivo: str
```

- [ ] **Step 5: Ejecutar test para verificar que pasa**

Run: `python -m pytest tests/domain/test_moderacion.py -v`
Expected: 6 tests PASS

- [ ] **Step 6: Commit**

```bash
git add domain/moderacion/ tests/domain/test_moderacion.py docs/modulo_moderacio_views.md
git commit -m "feat(domain): add moderation state machine with valid transitions"
```

---

## Task 3: Entidades de dominio Mensaje y Recurso

**Files:**
- Create: `domain/mensaje/entidades.py`
- Create: `domain/mensaje/eventos.py`
- Create: `domain/recurso/entidades.py`
- Test: `tests/domain/test_mensaje.py`
- Test: `tests/domain/test_recurso.py`
- Doc: `docs/modulo_post_views.md`

- [ ] **Step 1: Documentar el módulo actual de post views**

Crear `docs/modulo_post_views.md`:

```markdown
# Módulo: xarxa/post/views.py

## Propósito
Gestiona la creación, visualización y votación de posts/debates.

## Modelos involucrados
- `Post` (xarxa/post/models.py) — árbol de hilos, campos: titol, text, pare (FK self), autor, cela, moderacio, rank_score, num_comments, recursos (M2M), etiquetes (M2M)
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
| `enviarMailPost` | (función interna) | Envía email al suscriptor sobre nuevo post. | N/A |

## Forms
- `postForm` — campos: titol, text, etiquetes (M2M autocomplete)
- `VoteForm` — campo: post (pk)
- `RecursForm` — campos: url, descripcio, etiquetes
- `etiquetaForm` / `newEtiquetaForm` — para añadir etiquetas inline

## Problemas detectados (de auditoria_logica_vistas.md)
- `postCreateView`: orquestación en cascada sin transacción (165-200). Si falla creación de Recurs, queda Post sin recurso asociado.
- Emails y notificaciones disparados desde la view (203-218): N+1 por suscriptor.
- Patrón etiqueta get-or-create duplicado (132-145, 39-49).
- Patrón voted list duplicado (26-30, 59-63).
- Patrón get_cela + UserProfile.get_or_create repetido.

## Decisiones de diseño no obvias
- `Post.with_votes` es un manager custom que anota `votes=Count('vote')`. Se usa en forum y postView.
- La función `enviarMailPost` usa fail_silently=True — los errores de email se tragan.
- Si un post es respuesta a un recurso, el redirect va a la página del recurso, no del post.
```

- [ ] **Step 2: Escribir tests de entidad Mensaje**

```python
# tests/domain/test_mensaje.py
import pytest
from domain.mensaje.entidades import Mensaje
from domain.moderacion.estados import EstadoModeracion


def test_crear_mensaje_raiz():
    m = Mensaje(
        titulo='Test',
        texto='Contenido',
        autor_id=1,
        celda_id=1,
    )
    assert m.padre_id is None
    assert m.moderacion == EstadoModeracion.EN_TRAMITE
    assert m.etiqueta_ids == []
    assert m.recurso_ids == []


def test_crear_mensaje_respuesta():
    m = Mensaje(
        titulo='Re:Test',
        texto='Respuesta',
        autor_id=1,
        celda_id=1,
        padre_id=42,
    )
    assert m.padre_id == 42


def test_titulo_no_vacio():
    with pytest.raises(ValueError):
        Mensaje(
            titulo='',
            texto='Algo',
            autor_id=1,
            celda_id=1,
        )


def test_titulo_max_length():
    with pytest.raises(ValueError):
        Mensaje(
            titulo='x' * 41,
            texto='Algo',
            autor_id=1,
            celda_id=1,
        )
```

- [ ] **Step 3: Ejecutar test para verificar que falla**

Run: `python -m pytest tests/domain/test_mensaje.py -v`
Expected: FAIL con `ModuleNotFoundError: No module named 'domain.mensaje.entidades'`

- [ ] **Step 4: Implementar entidad Mensaje**

```python
# domain/mensaje/entidades.py
from pydantic import BaseModel, field_validator
from typing import Optional

from domain.moderacion.estados import EstadoModeracion


class Mensaje(BaseModel):
    titulo: str
    texto: str
    autor_id: int
    celda_id: int
    padre_id: Optional[int] = None
    moderacion: EstadoModeracion = EstadoModeracion.EN_TRAMITE
    etiqueta_ids: list[int] = []
    recurso_ids: list[int] = []

    @field_validator('titulo')
    @classmethod
    def titulo_no_vacio(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('El título no puede estar vacío')
        if len(v) > 40:
            raise ValueError('El título no puede superar 40 caracteres')
        return v
```

```python
# domain/mensaje/eventos.py
from domain.eventos.base import DomainEvent


class MensajeCreado(DomainEvent):
    mensaje_id: int
    autor_id: int
    celda_id: int
    padre_id: int | None = None
    es_raiz: bool = True
```

- [ ] **Step 5: Ejecutar test para verificar que pasa**

Run: `python -m pytest tests/domain/test_mensaje.py -v`
Expected: 4 tests PASS

- [ ] **Step 6: Escribir tests de entidad Recurso**

```python
# tests/domain/test_recurso.py
import pytest
from domain.recurso.entidades import Recurso
from domain.moderacion.estados import EstadoModeracion


def test_crear_recurso_con_url():
    r = Recurso(
        descripcion='Un sitio web',
        url='https://example.com',
        entradilla='Texto introductorio',
        autor_id=1,
        celda_id=1,
    )
    assert r.moderacion == EstadoModeracion.EN_TRAMITE
    assert r.adjunto_path is None
    assert r.cuerpo == ''


def test_crear_recurso_con_adjunto():
    r = Recurso(
        descripcion='Un PDF',
        url='',
        entradilla='Documento adjunto',
        autor_id=1,
        celda_id=1,
        adjunto_path='documents/2026/04/10/archivo.pdf',
    )
    assert r.adjunto_path == 'documents/2026/04/10/archivo.pdf'


def test_entradilla_obligatoria():
    with pytest.raises(ValueError):
        Recurso(
            descripcion='Algo',
            url='https://example.com',
            entradilla='',
            autor_id=1,
            celda_id=1,
        )
```

- [ ] **Step 7: Ejecutar test para verificar que falla**

Run: `python -m pytest tests/domain/test_recurso.py -v`
Expected: FAIL con `ModuleNotFoundError: No module named 'domain.recurso.entidades'`

- [ ] **Step 8: Implementar entidad Recurso**

```python
# domain/recurso/entidades.py
from pydantic import BaseModel, field_validator
from typing import Optional

from domain.moderacion.estados import EstadoModeracion


class Recurso(BaseModel):
    descripcion: str
    url: str
    entradilla: str
    autor_id: int
    celda_id: int
    moderacion: EstadoModeracion = EstadoModeracion.EN_TRAMITE
    adjunto_path: Optional[str] = None
    cuerpo: str = ''
    etiqueta_ids: list[int] = []
    post_debate_id: Optional[int] = None

    @field_validator('entradilla')
    @classmethod
    def entradilla_no_vacia(cls, v: str) -> str:
        if not v.strip():
            raise ValueError('La entradilla es obligatoria')
        return v
```

- [ ] **Step 9: Ejecutar test para verificar que pasa**

Run: `python -m pytest tests/domain/test_recurso.py -v`
Expected: 3 tests PASS

- [ ] **Step 10: Commit**

```bash
git add domain/mensaje/ domain/recurso/ tests/domain/test_mensaje.py tests/domain/test_recurso.py docs/modulo_post_views.md
git commit -m "feat(domain): add Mensaje and Recurso entities with Pydantic validation"
```

---

## Task 4: Repositorios — Protocols e implementaciones Django

**Files:**
- Create: `domain/mensaje/repositorio.py`
- Create: `domain/recurso/repositorio.py`
- Create: `domain/etiqueta/repositorio.py`
- Create: `domain/etiqueta/servicios.py`
- Create: `infraestructura/django/repositorios/mensaje_repo.py`
- Create: `infraestructura/django/repositorios/recurso_repo.py`
- Create: `infraestructura/django/repositorios/etiqueta_repo.py`
- Test: `tests/domain/test_etiqueta_service.py`

- [ ] **Step 1: Definir Protocol IMensajeRepository**

```python
# domain/mensaje/repositorio.py
from typing import Protocol, Optional

from domain.mensaje.entidades import Mensaje


class IMensajeRepository(Protocol):
    def guardar(self, mensaje: Mensaje) -> int:
        """Persiste un mensaje y retorna su ID."""
        ...

    def obtener_por_id(self, mensaje_id: int) -> Optional[Mensaje]:
        ...

    def obtener_raiz(self, mensaje_id: int) -> int:
        """Retorna el ID del mensaje raíz del hilo."""
        ...

    def actualizar_num_comments_ancestros(self, mensaje_id: int) -> None:
        """Incrementa num_comments en todos los ancestros."""
        ...

    def agregar_etiquetas(self, mensaje_id: int, etiqueta_ids: list[int]) -> None:
        ...

    def agregar_recursos(self, mensaje_id: int, recurso_ids: list[int]) -> None:
        ...
```

- [ ] **Step 2: Definir Protocol IRecursoRepository**

```python
# domain/recurso/repositorio.py
from typing import Protocol, Optional

from domain.recurso.entidades import Recurso


class IRecursoRepository(Protocol):
    def guardar(self, recurso: Recurso) -> int:
        """Persiste un recurso y retorna su ID."""
        ...

    def obtener_por_id(self, recurso_id: int) -> Optional[Recurso]:
        ...

    def obtener_o_crear(self, celda_id: int, descripcion: str, url: str) -> tuple[int, bool]:
        """Retorna (recurso_id, fue_creado)."""
        ...

    def agregar_etiquetas(self, recurso_id: int, etiqueta_ids: list[int]) -> None:
        ...

    def asignar_post_debate(self, recurso_id: int, post_id: int) -> None:
        ...
```

- [ ] **Step 3: Definir Protocol IEtiquetaRepository y servicio**

```python
# domain/etiqueta/repositorio.py
from typing import Protocol


class IEtiquetaRepository(Protocol):
    def obtener_por_id(self, etiqueta_id: int, celda_id: int) -> int | None:
        """Retorna el ID si existe, None si no."""
        ...

    def crear(self, nombre: str, celda_id: int) -> int:
        """Crea una etiqueta y retorna su ID."""
        ...

    def obtener_ids_por_celda(self, celda_id: int) -> dict[str, int]:
        """Retorna {nombre: id} de todas las etiquetas de una celda."""
        ...
```

```python
# domain/etiqueta/servicios.py
from domain.etiqueta.repositorio import IEtiquetaRepository


def obtener_o_crear_etiquetas(
    nombres_o_ids: list[str],
    celda_id: int,
    repo: IEtiquetaRepository,
) -> list[int]:
    """
    Recibe una lista mixta de PKs (strings numéricas) o nombres de etiqueta.
    Para cada elemento:
      - Si es un PK válido que existe en la celda, lo usa.
      - Si no, crea la etiqueta con ese nombre.
    Retorna lista de IDs.
    """
    resultado = []
    for item in nombres_o_ids:
        etiqueta_id = None
        try:
            pk = int(item)
            etiqueta_id = repo.obtener_por_id(pk, celda_id)
        except (ValueError, TypeError):
            pass

        if etiqueta_id is None:
            etiqueta_id = repo.crear(item, celda_id)

        resultado.append(etiqueta_id)
    return resultado
```

- [ ] **Step 4: Escribir test del servicio de etiquetas**

```python
# tests/domain/test_etiqueta_service.py
from domain.etiqueta.servicios import obtener_o_crear_etiquetas


class FakeEtiquetaRepo:
    def __init__(self):
        self._etiquetas: dict[int, tuple[str, int]] = {
            1: ('Python', 10),
            2: ('Django', 10),
        }
        self._next_id = 100

    def obtener_por_id(self, etiqueta_id: int, celda_id: int) -> int | None:
        if etiqueta_id in self._etiquetas:
            nombre, cid = self._etiquetas[etiqueta_id]
            if cid == celda_id:
                return etiqueta_id
        return None

    def crear(self, nombre: str, celda_id: int) -> int:
        eid = self._next_id
        self._next_id += 1
        self._etiquetas[eid] = (nombre, celda_id)
        return eid

    def obtener_ids_por_celda(self, celda_id: int) -> dict[str, int]:
        return {n: eid for eid, (n, c) in self._etiquetas.items() if c == celda_id}


def test_obtener_existente_por_pk():
    repo = FakeEtiquetaRepo()
    ids = obtener_o_crear_etiquetas(['1'], celda_id=10, repo=repo)
    assert ids == [1]


def test_crear_nueva_por_nombre():
    repo = FakeEtiquetaRepo()
    ids = obtener_o_crear_etiquetas(['React'], celda_id=10, repo=repo)
    assert ids == [100]


def test_pk_invalido_crea_nueva():
    repo = FakeEtiquetaRepo()
    ids = obtener_o_crear_etiquetas(['999'], celda_id=10, repo=repo)
    assert ids == [100]  # 999 no existe, se crea con nombre '999'


def test_mixto_pk_y_nombre():
    repo = FakeEtiquetaRepo()
    ids = obtener_o_crear_etiquetas(['1', 'React', '2'], celda_id=10, repo=repo)
    assert ids == [1, 100, 2]
```

- [ ] **Step 5: Ejecutar test para verificar que pasa**

Run: `python -m pytest tests/domain/test_etiqueta_service.py -v`
Expected: 4 tests PASS

- [ ] **Step 6: Implementar repositorios Django**

```python
# infraestructura/django/repositorios/mensaje_repo.py
from typing import Optional

from xarxa.post.models import Post
from domain.mensaje.entidades import Mensaje
from domain.moderacion.estados import EstadoModeracion


class DjangoMensajeRepository:
    def guardar(self, mensaje: Mensaje) -> int:
        post = Post.objects.create(
            titol=mensaje.titulo,
            text=mensaje.texto,
            autor_id=mensaje.autor_id,
            cela_id=mensaje.celda_id,
            pare_id=mensaje.padre_id,
            moderacio=mensaje.moderacion.value,
        )
        return post.pk

    def obtener_por_id(self, mensaje_id: int) -> Optional[Mensaje]:
        post = Post.objects.filter(pk=mensaje_id).first()
        if post is None:
            return None
        return Mensaje(
            titulo=post.titol,
            texto=post.text,
            autor_id=post.autor_id,
            celda_id=post.cela_id,
            padre_id=post.pare_id,
            moderacion=EstadoModeracion(post.moderacio),
            etiqueta_ids=list(post.etiquetes.values_list('pk', flat=True)),
            recurso_ids=list(post.recursos.values_list('pk', flat=True)),
        )

    def obtener_raiz(self, mensaje_id: int) -> int:
        post = Post.objects.get(pk=mensaje_id)
        current = post
        while current.pare is not None:
            current = current.pare
        return current.pk

    def actualizar_num_comments_ancestros(self, mensaje_id: int) -> None:
        post = Post.objects.get(pk=mensaje_id)
        ancestro = post.pare
        while ancestro is not None:
            ancestro.num_comments = ancestro.num_comments + 1
            ancestro.save()
            ancestro = ancestro.pare

    def agregar_etiquetas(self, mensaje_id: int, etiqueta_ids: list[int]) -> None:
        post = Post.objects.get(pk=mensaje_id)
        post.etiquetes.add(*etiqueta_ids)

    def agregar_recursos(self, mensaje_id: int, recurso_ids: list[int]) -> None:
        post = Post.objects.get(pk=mensaje_id)
        post.recursos.add(*recurso_ids)
```

```python
# infraestructura/django/repositorios/recurso_repo.py
from typing import Optional

from xarxa.recurs.models import Recurs
from domain.recurso.entidades import Recurso
from domain.moderacion.estados import EstadoModeracion


class DjangoRecursoRepository:
    def guardar(self, recurso: Recurso) -> int:
        rec = Recurs.objects.create(
            descripcio=recurso.descripcion,
            url=recurso.url,
            entradilla=recurso.entradilla,
            cuerpo=recurso.cuerpo,
            autor=str(recurso.autor_id),
            cela_id=recurso.celda_id,
            moderacio=recurso.moderacion.value,
        )
        if recurso.adjunto_path:
            rec.adjunt.name = recurso.adjunto_path
            rec.save()
        return rec.pk

    def obtener_por_id(self, recurso_id: int) -> Optional[Recurso]:
        rec = Recurs.objects.filter(pk=recurso_id).first()
        if rec is None:
            return None
        return Recurso(
            descripcion=rec.descripcio,
            url=rec.url,
            entradilla=rec.entradilla,
            cuerpo=rec.cuerpo,
            autor_id=int(rec.autor) if rec.autor else 0,
            celda_id=rec.cela_id,
            moderacion=EstadoModeracion(rec.moderacio),
            adjunto_path=rec.adjunt.name if rec.adjunt else None,
            etiqueta_ids=list(rec.etiquetes.values_list('pk', flat=True)),
            post_debate_id=rec.post_debat_id,
        )

    def obtener_o_crear(self, celda_id: int, descripcion: str, url: str) -> tuple[int, bool]:
        rec, created = Recurs.objects.get_or_create(
            cela_id=celda_id, descripcio=descripcion, url=url,
        )
        return rec.pk, created

    def agregar_etiquetas(self, recurso_id: int, etiqueta_ids: list[int]) -> None:
        rec = Recurs.objects.get(pk=recurso_id)
        rec.etiquetes.add(*etiqueta_ids)

    def asignar_post_debate(self, recurso_id: int, post_id: int) -> None:
        Recurs.objects.filter(pk=recurso_id).update(post_debat_id=post_id)
```

```python
# infraestructura/django/repositorios/etiqueta_repo.py
from xarxa.etiqueta.models import Etiqueta


class DjangoEtiquetaRepository:
    def obtener_por_id(self, etiqueta_id: int, celda_id: int) -> int | None:
        if Etiqueta.objects.filter(pk=etiqueta_id, cela_id=celda_id).exists():
            return etiqueta_id
        return None

    def crear(self, nombre: str, celda_id: int) -> int:
        etq = Etiqueta.objects.create(nom=nombre, cela_id=celda_id)
        return etq.pk

    def obtener_ids_por_celda(self, celda_id: int) -> dict[str, int]:
        return dict(
            Etiqueta.objects.filter(cela_id=celda_id).values_list('nom', 'pk')
        )
```

- [ ] **Step 7: Commit**

```bash
git add domain/mensaje/repositorio.py domain/recurso/repositorio.py domain/etiqueta/repositorio.py domain/etiqueta/servicios.py
git add infraestructura/django/repositorios/
git add tests/domain/test_etiqueta_service.py
git commit -m "feat(ddd): add repository protocols, Django implementations, and tag service"
```

---

## Task 5: Caso de uso CrearPostConRecursos

**Files:**
- Create: `aplicacion/casos_uso/crear_post_con_recursos.py`
- Test: `tests/aplicacion/test_crear_post.py`

- [ ] **Step 1: Escribir tests del caso de uso**

```python
# tests/aplicacion/test_crear_post.py
import pytest
from aplicacion.casos_uso.crear_post_con_recursos import CrearPostConRecursosCasoDeUso


class FakeMensajeRepo:
    def __init__(self):
        self._posts = {}
        self._next_id = 1
        self._etiquetas = {}
        self._recursos = {}
        self._comments_updated = []

    def guardar(self, mensaje):
        pid = self._next_id
        self._next_id += 1
        self._posts[pid] = mensaje
        return pid

    def obtener_raiz(self, mensaje_id):
        return mensaje_id

    def actualizar_num_comments_ancestros(self, mensaje_id):
        self._comments_updated.append(mensaje_id)

    def agregar_etiquetas(self, mensaje_id, etiqueta_ids):
        self._etiquetas[mensaje_id] = etiqueta_ids

    def agregar_recursos(self, mensaje_id, recurso_ids):
        self._recursos[mensaje_id] = recurso_ids


class FakeRecursoRepo:
    def __init__(self):
        self._next_id = 100
        self._recursos = {}

    def obtener_o_crear(self, celda_id, descripcion, url):
        key = (celda_id, descripcion, url)
        if key in self._recursos:
            return self._recursos[key], False
        rid = self._next_id
        self._next_id += 1
        self._recursos[key] = rid
        return rid, True

    def agregar_etiquetas(self, recurso_id, etiqueta_ids):
        pass

    def asignar_post_debate(self, recurso_id, post_id):
        pass


class FakeEtiquetaRepo:
    def obtener_por_id(self, etiqueta_id, celda_id):
        if etiqueta_id < 50:
            return etiqueta_id
        return None

    def crear(self, nombre, celda_id):
        return 200


class FakeDispatcher:
    def __init__(self):
        self.eventos = []

    def publicar(self, evento):
        self.eventos.append(evento)


def make_caso_uso():
    msg_repo = FakeMensajeRepo()
    rec_repo = FakeRecursoRepo()
    etq_repo = FakeEtiquetaRepo()
    dispatcher = FakeDispatcher()
    caso = CrearPostConRecursosCasoDeUso(
        mensaje_repo=msg_repo,
        recurso_repo=rec_repo,
        etiqueta_repo=etq_repo,
        dispatcher=dispatcher,
    )
    return caso, msg_repo, rec_repo, dispatcher


def test_crear_post_simple():
    caso, msg_repo, _, dispatcher = make_caso_uso()
    resultado = caso.ejecutar(
        titulo='Mi post',
        texto='Contenido del post',
        autor_id=1,
        celda_id=10,
        etiqueta_nombres_o_ids=['1', '2'],
    )
    assert resultado.mensaje_id == 1
    assert 1 in msg_repo._etiquetas
    assert len(dispatcher.eventos) == 1


def test_crear_post_respuesta_incrementa_comments():
    caso, msg_repo, _, _ = make_caso_uso()
    resultado = caso.ejecutar(
        titulo='Re:Algo',
        texto='Respuesta',
        autor_id=1,
        celda_id=10,
        padre_id=42,
    )
    assert resultado.mensaje_id == 1
    assert 1 in msg_repo._comments_updated


def test_crear_post_con_recurso_url():
    caso, msg_repo, rec_repo, _ = make_caso_uso()
    resultado = caso.ejecutar(
        titulo='Post con recurso',
        texto='Mira este link',
        autor_id=1,
        celda_id=10,
        recursos=[{'url': 'https://example.com', 'descripcion': 'Ejemplo'}],
    )
    assert resultado.mensaje_id == 1
    assert 1 in msg_repo._recursos
    assert len(msg_repo._recursos[1]) == 1
```

- [ ] **Step 2: Ejecutar test para verificar que falla**

Run: `python -m pytest tests/aplicacion/test_crear_post.py -v`
Expected: FAIL con `ModuleNotFoundError`

- [ ] **Step 3: Implementar caso de uso**

```python
# aplicacion/casos_uso/crear_post_con_recursos.py
from dataclasses import dataclass
from typing import Optional

from domain.mensaje.entidades import Mensaje
from domain.mensaje.eventos import MensajeCreado
from domain.mensaje.repositorio import IMensajeRepository
from domain.recurso.repositorio import IRecursoRepository
from domain.etiqueta.repositorio import IEtiquetaRepository
from domain.etiqueta.servicios import obtener_o_crear_etiquetas
from infraestructura.eventos.dispatcher import EventDispatcher


@dataclass
class ResultadoCrearPost:
    mensaje_id: int
    recurso_ids: list[int]


class CrearPostConRecursosCasoDeUso:
    def __init__(
        self,
        mensaje_repo: IMensajeRepository,
        recurso_repo: IRecursoRepository,
        etiqueta_repo: IEtiquetaRepository,
        dispatcher: EventDispatcher,
    ):
        self._mensaje_repo = mensaje_repo
        self._recurso_repo = recurso_repo
        self._etiqueta_repo = etiqueta_repo
        self._dispatcher = dispatcher

    def ejecutar(
        self,
        titulo: str,
        texto: str,
        autor_id: int,
        celda_id: int,
        padre_id: Optional[int] = None,
        etiqueta_nombres_o_ids: Optional[list[str]] = None,
        recursos: Optional[list[dict]] = None,
    ) -> ResultadoCrearPost:
        # 1. Crear entidad de dominio (Pydantic valida invariantes)
        mensaje = Mensaje(
            titulo=titulo,
            texto=texto,
            autor_id=autor_id,
            celda_id=celda_id,
            padre_id=padre_id,
        )

        # 2. Persistir mensaje
        mensaje_id = self._mensaje_repo.guardar(mensaje)

        # 3. Resolver etiquetas
        if etiqueta_nombres_o_ids:
            etiqueta_ids = obtener_o_crear_etiquetas(
                etiqueta_nombres_o_ids, celda_id, self._etiqueta_repo,
            )
            self._mensaje_repo.agregar_etiquetas(mensaje_id, etiqueta_ids)

        # 4. Procesar recursos
        recurso_ids_creados = []
        for rec_data in (recursos or []):
            url = rec_data.get('url', '').strip()
            descripcion = rec_data.get('descripcion', '').strip()
            if not url:
                continue

            rec_id, fue_creado = self._recurso_repo.obtener_o_crear(
                celda_id, descripcion, url,
            )
            recurso_ids_creados.append(rec_id)

            if fue_creado:
                # Crear post de debate para el recurso
                post_debate = Mensaje(
                    titulo=url,
                    texto=f'Discussio del recurs: {descripcion}',
                    autor_id=autor_id,
                    celda_id=celda_id,
                )
                post_debate_id = self._mensaje_repo.guardar(post_debate)
                self._recurso_repo.asignar_post_debate(rec_id, post_debate_id)

        if recurso_ids_creados:
            self._mensaje_repo.agregar_recursos(mensaje_id, recurso_ids_creados)

        # 5. Actualizar num_comments en ancestros si es respuesta
        if padre_id is not None:
            self._mensaje_repo.actualizar_num_comments_ancestros(mensaje_id)

        # 6. Publicar evento de dominio
        es_raiz = padre_id is None
        self._dispatcher.publicar(MensajeCreado(
            mensaje_id=mensaje_id,
            autor_id=autor_id,
            celda_id=celda_id,
            padre_id=padre_id,
            es_raiz=es_raiz,
        ))

        return ResultadoCrearPost(
            mensaje_id=mensaje_id,
            recurso_ids=recurso_ids_creados,
        )
```

- [ ] **Step 4: Ejecutar test para verificar que pasa**

Run: `python -m pytest tests/aplicacion/test_crear_post.py -v`
Expected: 3 tests PASS

- [ ] **Step 5: Commit**

```bash
git add aplicacion/casos_uso/crear_post_con_recursos.py tests/aplicacion/test_crear_post.py
git commit -m "feat(app): add CrearPostConRecursos use case with TDD"
```

---

## Task 6: Caso de uso ModerarContenido

**Files:**
- Create: `aplicacion/casos_uso/moderar_contenido.py`
- Test: `tests/aplicacion/test_moderar.py`

- [ ] **Step 1: Escribir tests del caso de uso**

```python
# tests/aplicacion/test_moderar.py
import pytest
from aplicacion.casos_uso.moderar_contenido import ModerarContenidoCasoDeUso
from domain.moderacion.estados import EstadoModeracion
from domain.moderacion.maquina_estados import TransicionInvalida


class FakeContenidoRepo:
    def __init__(self):
        self._estados = {}
        self._comentarios = {}

    def obtener_estado(self, content_type, object_id):
        return self._estados.get((content_type, object_id), EstadoModeracion.EN_TRAMITE)

    def actualizar_estado(self, content_type, object_id, nuevo_estado):
        self._estados[(content_type, object_id)] = nuevo_estado

    def agregar_comentario_moderacion(self, content_type, object_id, autor_id, texto):
        self._comentarios[(content_type, object_id)] = texto

    def obtener_autor_id(self, content_type, object_id):
        return 99


class FakeDispatcher:
    def __init__(self):
        self.eventos = []

    def publicar(self, evento):
        self.eventos.append(evento)


def make_caso_uso():
    repo = FakeContenidoRepo()
    dispatcher = FakeDispatcher()
    caso = ModerarContenidoCasoDeUso(repo=repo, dispatcher=dispatcher)
    return caso, repo, dispatcher


def test_aprobar_post():
    caso, repo, dispatcher = make_caso_uso()
    caso.ejecutar(
        content_type='post',
        object_id=1,
        moderador_id=10,
        accion='aprobar',
    )
    assert repo._estados[('post', 1)] == EstadoModeracion.APROBADO
    assert len(dispatcher.eventos) == 1


def test_rechazar_post_con_motivo():
    caso, repo, dispatcher = make_caso_uso()
    caso.ejecutar(
        content_type='post',
        object_id=1,
        moderador_id=10,
        accion='rechazar',
        motivo='Contenido inapropiado',
    )
    assert repo._estados[('post', 1)] == EstadoModeracion.RECHAZADO
    assert repo._comentarios[('post', 1)] == 'Contenido inapropiado'


def test_rechazar_sin_motivo_falla():
    caso, _, _ = make_caso_uso()
    with pytest.raises(ValueError, match='motivo'):
        caso.ejecutar(
            content_type='post',
            object_id=1,
            moderador_id=10,
            accion='rechazar',
        )


def test_aprobar_ya_aprobado_falla():
    caso, repo, _ = make_caso_uso()
    repo._estados[('post', 1)] = EstadoModeracion.APROBADO
    with pytest.raises(TransicionInvalida):
        caso.ejecutar(
            content_type='post',
            object_id=1,
            moderador_id=10,
            accion='rechazar',
        )
```

- [ ] **Step 2: Ejecutar test para verificar que falla**

Run: `python -m pytest tests/aplicacion/test_moderar.py -v`
Expected: FAIL con `ModuleNotFoundError`

- [ ] **Step 3: Implementar caso de uso**

```python
# aplicacion/casos_uso/moderar_contenido.py
from domain.moderacion.estados import EstadoModeracion
from domain.moderacion.maquina_estados import transicionar
from domain.moderacion.eventos import ContenidoAprobado, ContenidoRechazado
from infraestructura.eventos.dispatcher import EventDispatcher


class IContenidoModeradoRepository:
    """Interfaz genérica para cualquier contenido moderable (post, recurs, etiqueta)."""

    def obtener_estado(self, content_type: str, object_id: int) -> EstadoModeracion:
        ...

    def actualizar_estado(self, content_type: str, object_id: int, nuevo_estado: EstadoModeracion) -> None:
        ...

    def agregar_comentario_moderacion(self, content_type: str, object_id: int, autor_id: int, texto: str) -> None:
        ...

    def obtener_autor_id(self, content_type: str, object_id: int) -> int:
        ...


class ModerarContenidoCasoDeUso:
    def __init__(self, repo: IContenidoModeradoRepository, dispatcher: EventDispatcher):
        self._repo = repo
        self._dispatcher = dispatcher

    def ejecutar(
        self,
        content_type: str,
        object_id: int,
        moderador_id: int,
        accion: str,
        motivo: str = '',
    ) -> None:
        estado_actual = self._repo.obtener_estado(content_type, object_id)

        if accion == 'aprobar':
            nuevo_estado = EstadoModeracion.APROBADO
        elif accion == 'rechazar':
            if not motivo.strip():
                raise ValueError('Se debe indicar un motivo para el rechazo')
            nuevo_estado = EstadoModeracion.RECHAZADO
        else:
            raise ValueError(f'Acción no reconocida: {accion}')

        # Validar transición (lanza TransicionInvalida si no es válida)
        transicionar(estado_actual, nuevo_estado)

        # Persistir
        self._repo.actualizar_estado(content_type, object_id, nuevo_estado)

        if accion == 'rechazar':
            self._repo.agregar_comentario_moderacion(
                content_type, object_id, moderador_id, motivo,
            )

        # Publicar evento
        if nuevo_estado == EstadoModeracion.APROBADO:
            self._dispatcher.publicar(ContenidoAprobado(
                content_type=content_type,
                object_id=object_id,
                moderador_id=moderador_id,
            ))
        else:
            self._dispatcher.publicar(ContenidoRechazado(
                content_type=content_type,
                object_id=object_id,
                moderador_id=moderador_id,
                motivo=motivo,
            ))

- [ ] **Step 4: Ejecutar test para verificar que pasa**

Run: `python -m pytest tests/aplicacion/test_moderar.py -v`
Expected: 4 tests PASS

- [ ] **Step 5: Commit**

```bash
git add aplicacion/casos_uso/moderar_contenido.py tests/aplicacion/test_moderar.py
git commit -m "feat(app): add ModerarContenido use case with state machine validation"
```

---

## Task 7: Caso de uso CrearRecursoConDebate

**Files:**
- Create: `aplicacion/casos_uso/crear_recurso_con_debate.py`
- Test: `tests/aplicacion/test_crear_recurso.py`
- Doc: `docs/modulo_recurs_views.md`

- [ ] **Step 1: Documentar el módulo actual de recurs views**

Crear `docs/modulo_recurs_views.md`:

```markdown
# Módulo: xarxa/recurs/views.py

## Propósito
Gestiona la creación, visualización y organización de recursos (archivos, URLs).

## Modelos involucrados
- `Recurs` (xarxa/recurs/models.py) — url, descripcio, entradilla, cuerpo, adjunt (FileField max 5MB), post_debat (FK Post), moderacio, etiquetes (M2M), datosFicha (M2M Etiqueta)
- `Post` (xarxa/post/models.py) — se crea uno automáticamente como "debate del recurso"
- `Etiqueta` (xarxa/etiqueta/models.py) — etiquetas asociadas al recurso
- `Ficha` (xarxa/ficha/models.py) — plantilla de datos estructurados

## Vistas

| Vista | URL pattern | Qué hace | Permisos |
|-------|------------|----------|----------|
| `recursview` | `/recurs/<pk>/` | Muestra un recurso con posts relacionados y su debate. | Ninguno |
| `recursosview` | `/recurs/` | Lista todos los recursos de la cela (excluye rechazados). | Ninguno |
| `zonarecurs` | `/recurs/zona/` | Lista zonas (etiquetas tipo M) y fichas para crear recurso. | Ninguno |
| `zonaview` | `/recurs/zona/<pkzona>/` | Recursos filtrados por zona. | Ninguno |
| `recursCreateView` | `/recurs/crear/` | Crea recurso + post debate + etiquetas. Sin transaction.atomic. | Login requerido |

## Problemas detectados
- `recursCreateView`: creación en cascada Post+Recurs sin transacción. Si falla la creación del Recurs, queda un Post huérfano.
- Usa `MultiValueDictKeyError` como control de flujo en vez de `request.FILES.get('adjunt')`.
- Patrón etiqueta get-or-create duplicado (88-102).
- `request.REQUEST` obsoleto en Django >= 1.9.

## Decisiones de diseño no obvias
- Cada recurso tiene un post de debate asociado automáticamente (`post_debat`).
- La ficha (idficha) se recibe por `request.REQUEST` para determinar qué campos mostrar en el form.
```

- [ ] **Step 2: Escribir tests del caso de uso**

```python
# tests/aplicacion/test_crear_recurso.py
import pytest
from aplicacion.casos_uso.crear_recurso_con_debate import CrearRecursoConDebateCasoDeUso


class FakeMensajeRepo:
    def __init__(self):
        self._next_id = 1

    def guardar(self, mensaje):
        pid = self._next_id
        self._next_id += 1
        return pid

    def agregar_recursos(self, mensaje_id, recurso_ids):
        pass


class FakeRecursoRepo:
    def __init__(self):
        self._next_id = 100
        self._recursos = {}
        self._debate_asignado = {}
        self._etiquetas = {}

    def guardar(self, recurso):
        rid = self._next_id
        self._next_id += 1
        return rid

    def asignar_post_debate(self, recurso_id, post_id):
        self._debate_asignado[recurso_id] = post_id

    def agregar_etiquetas(self, recurso_id, etiqueta_ids):
        self._etiquetas[recurso_id] = etiqueta_ids


class FakeEtiquetaRepo:
    def obtener_por_id(self, etiqueta_id, celda_id):
        return etiqueta_id if etiqueta_id < 50 else None

    def crear(self, nombre, celda_id):
        return 200


class FakeDispatcher:
    def __init__(self):
        self.eventos = []

    def publicar(self, evento):
        self.eventos.append(evento)


def make_caso_uso():
    msg_repo = FakeMensajeRepo()
    rec_repo = FakeRecursoRepo()
    etq_repo = FakeEtiquetaRepo()
    dispatcher = FakeDispatcher()
    caso = CrearRecursoConDebateCasoDeUso(
        mensaje_repo=msg_repo,
        recurso_repo=rec_repo,
        etiqueta_repo=etq_repo,
        dispatcher=dispatcher,
    )
    return caso, msg_repo, rec_repo, dispatcher


def test_crear_recurso_crea_post_debate():
    caso, msg_repo, rec_repo, _ = make_caso_uso()
    resultado = caso.ejecutar(
        descripcion='Un PDF',
        url='https://example.com/doc.pdf',
        entradilla='Documento sobre X',
        autor_id=1,
        celda_id=10,
    )
    assert resultado.recurso_id == 100
    assert resultado.post_debate_id == 1
    assert rec_repo._debate_asignado[100] == 1


def test_crear_recurso_con_etiquetas():
    caso, _, rec_repo, _ = make_caso_uso()
    resultado = caso.ejecutar(
        descripcion='Algo',
        url='https://example.com',
        entradilla='Texto',
        autor_id=1,
        celda_id=10,
        etiqueta_nombres_o_ids=['1', 'NuevaTag'],
    )
    assert rec_repo._etiquetas[100] == [1, 200]


def test_crear_recurso_con_adjunto():
    caso, _, _, _ = make_caso_uso()
    resultado = caso.ejecutar(
        descripcion='Informe',
        url='',
        entradilla='PDF adjunto',
        autor_id=1,
        celda_id=10,
        adjunto_path='documents/2026/04/informe.pdf',
    )
    assert resultado.recurso_id == 100
```

- [ ] **Step 3: Ejecutar test para verificar que falla**

Run: `python -m pytest tests/aplicacion/test_crear_recurso.py -v`
Expected: FAIL con `ModuleNotFoundError`

- [ ] **Step 4: Implementar caso de uso**

```python
# aplicacion/casos_uso/crear_recurso_con_debate.py
from dataclasses import dataclass
from typing import Optional

from domain.mensaje.entidades import Mensaje
from domain.mensaje.eventos import MensajeCreado
from domain.recurso.entidades import Recurso
from domain.mensaje.repositorio import IMensajeRepository
from domain.recurso.repositorio import IRecursoRepository
from domain.etiqueta.repositorio import IEtiquetaRepository
from domain.etiqueta.servicios import obtener_o_crear_etiquetas
from infraestructura.eventos.dispatcher import EventDispatcher


@dataclass
class ResultadoCrearRecurso:
    recurso_id: int
    post_debate_id: int


class CrearRecursoConDebateCasoDeUso:
    def __init__(
        self,
        mensaje_repo: IMensajeRepository,
        recurso_repo: IRecursoRepository,
        etiqueta_repo: IEtiquetaRepository,
        dispatcher: EventDispatcher,
    ):
        self._mensaje_repo = mensaje_repo
        self._recurso_repo = recurso_repo
        self._etiqueta_repo = etiqueta_repo
        self._dispatcher = dispatcher

    def ejecutar(
        self,
        descripcion: str,
        url: str,
        entradilla: str,
        autor_id: int,
        celda_id: int,
        cuerpo: str = '',
        adjunto_path: Optional[str] = None,
        etiqueta_nombres_o_ids: Optional[list[str]] = None,
    ) -> ResultadoCrearRecurso:
        # 1. Crear post debate
        post_debate = Mensaje(
            titulo=descripcion,
            texto=f'Discussio del recurs: \n {entradilla}',
            autor_id=autor_id,
            celda_id=celda_id,
        )
        post_debate_id = self._mensaje_repo.guardar(post_debate)

        # 2. Crear recurso
        recurso = Recurso(
            descripcion=descripcion,
            url=url,
            entradilla=entradilla,
            cuerpo=cuerpo,
            autor_id=autor_id,
            celda_id=celda_id,
            adjunto_path=adjunto_path,
            post_debate_id=post_debate_id,
        )
        recurso_id = self._recurso_repo.guardar(recurso)

        # 3. Asociar recurso al post debate
        self._mensaje_repo.agregar_recursos(post_debate_id, [recurso_id])
        self._recurso_repo.asignar_post_debate(recurso_id, post_debate_id)

        # 4. Resolver etiquetas
        if etiqueta_nombres_o_ids:
            etiqueta_ids = obtener_o_crear_etiquetas(
                etiqueta_nombres_o_ids, celda_id, self._etiqueta_repo,
            )
            self._recurso_repo.agregar_etiquetas(recurso_id, etiqueta_ids)

        # 5. Publicar evento
        self._dispatcher.publicar(MensajeCreado(
            mensaje_id=post_debate_id,
            autor_id=autor_id,
            celda_id=celda_id,
            es_raiz=True,
        ))

        return ResultadoCrearRecurso(
            recurso_id=recurso_id,
            post_debate_id=post_debate_id,
        )
```

- [ ] **Step 5: Ejecutar test para verificar que pasa**

Run: `python -m pytest tests/aplicacion/test_crear_recurso.py -v`
Expected: 3 tests PASS

- [ ] **Step 6: Commit**

```bash
git add aplicacion/casos_uso/crear_recurso_con_debate.py tests/aplicacion/test_crear_recurso.py docs/modulo_recurs_views.md
git commit -m "feat(app): add CrearRecursoConDebate use case with TDD"
```

---

## Task 8: Migrar postCreateView → caso de uso

**Files:**
- Modify: `xarxa/post/views.py:69-248`
- Modify: `xarxa/post/models.py:138-158` (eliminar signal `post_post_save`)

- [ ] **Step 1: Refactorizar postCreateView para delegar al caso de uso**

Reemplazar el cuerpo de `postCreateView` (líneas 69-248 de `xarxa/post/views.py`) con:

```python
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

        # Preparar dispatcher con handlers
        dispatcher = EventDispatcher()
        dispatcher.registrar(MensajeCreado, _handler_notificar_suscriptores)

        caso_uso = CrearPostConRecursosCasoDeUso(
            mensaje_repo=DjangoMensajeRepository(),
            recurso_repo=DjangoRecursoRepository(),
            etiqueta_repo=DjangoEtiquetaRepository(),
            dispatcher=dispatcher,
        )

        # Extraer datos del form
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

        # Suscripción automática
        if perfilusuari.tipusSubscripcio != 'X':
            perfilusuari.subscriure(resultado.mensaje_id)

        notif_messages.add_message(request, notif_messages.INFO, "Has creat un nou post", 'success')

        # Redirect
        if not pk:
            return redirect("/forum/post/" + str(resultado.mensaje_id))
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
    """Handler temporal de MensajeCreado — notifica suscriptores via notify + email."""
    post = Post.objects.get(pk=evento.mensaje_id)
    verbn = 'creat' if evento.es_raiz else 'respost'

    subscriptors = set(post.get_subscriptors())
    for usr in subscriptors:
        notify.send(post.autor, recipient=usr, verb=verbn, action_object=post,
                    description=post.titol + "  (" + str(post.etiquetes.all()) + ")", target=post.cela)
        up = UserProfile.objects.filter(user=usr, cela=post.cela).exclude(mailConf='N').first()
        if up:
            enviarMailPost(post, up.user.email)
```

- [ ] **Step 2: Eliminar signal post_post_save de models.py**

En `xarxa/post/models.py`, eliminar las líneas 138-158 (la función `post_post_save` y la conexión al signal). La actualización de `num_comments` ahora la hace el repositorio vía `actualizar_num_comments_ancestros` llamado desde el caso de uso.

- [ ] **Step 3: Verificar que el servidor arranca**

Run: `python manage.py check`
Expected: System check identified no issues.

- [ ] **Step 4: Commit**

```bash
git add xarxa/post/views.py xarxa/post/models.py
git commit -m "refactor(post): delegate postCreateView to CrearPostConRecursos use case"
```

---

## Task 9: Migrar acceptarRebutjarPost → caso de uso

**Files:**
- Modify: `cela/moderacioViews.py:20-49`

- [ ] **Step 1: Refactorizar acceptarRebutjarPost**

Reemplazar `acceptarRebutjarPost` en `cela/moderacioViews.py` (líneas 20-49):

```python
def acceptarRebutjarPost(request, pkpost, action):
    from django.db import transaction
    from aplicacion.casos_uso.moderar_contenido import ModerarContenidoCasoDeUso
    from domain.moderacion.maquina_estados import TransicionInvalida
    from domain.moderacion.eventos import ContenidoAprobado, ContenidoRechazado
    from infraestructura.eventos.dispatcher import EventDispatcher

    cela = get_cela(request)
    posts = Post.objects.filter(cela=cela).exclude(moderacio='A').exclude(moderacio='R')

    # Preparar dispatcher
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
        return render(request, "moderacio/mode_post.html", {'posts': posts})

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

    return render(request, "moderacio/mode_post.html", {'posts': posts})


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
            post = Post.objects.get(pk=object_id)
            from django.contrib.auth.models import User
            user = User.objects.get(pk=autor_id)
            post.missModeracio.create(author=user, body=texto)

    def obtener_autor_id(self, content_type, object_id):
        if content_type == 'post':
            return Post.objects.get(pk=object_id).autor_id


def _handler_notificar_moderacion(evento):
    """Handler para eventos de moderación — notifica al autor del contenido."""
    if evento.content_type == 'post':
        post = Post.objects.get(pk=evento.object_id)
        from django.contrib.auth.models import User
        moderador = User.objects.get(pk=evento.moderador_id)
        verb = 'acteptat' if hasattr(evento, 'motivo') is False or not hasattr(evento, 'motivo') else 'Rebutjat'
        from domain.moderacion.eventos import ContenidoAprobado
        verb = 'acteptat' if isinstance(evento, ContenidoAprobado) else 'Rebutjat'
        descripcion = post.text if isinstance(evento, ContenidoAprobado) else evento.motivo
        notify.send(moderador, recipient=post.autor, verb=verb,
                    action_object=post, description=descripcion, target=post.cela)
```

- [ ] **Step 2: Verificar que el servidor arranca**

Run: `python manage.py check`
Expected: System check identified no issues.

- [ ] **Step 3: Commit**

```bash
git add cela/moderacioViews.py
git commit -m "refactor(moderacio): delegate acceptarRebutjarPost to ModerarContenido use case"
```

---

## Task 10: Migrar recursCreateView → caso de uso

**Files:**
- Modify: `xarxa/recurs/views.py:48-117`

- [ ] **Step 1: Refactorizar recursCreateView**

Reemplazar `recursCreateView` en `xarxa/recurs/views.py` (líneas 48-117):

```python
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

        # Gestionar adjunto
        adjunto_path = None
        adjunto_file = request.FILES.get('adjunt')
        if adjunto_file:
            # Guardar el archivo temporalmente — el repositorio lo persistirá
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
            resultado = caso_uso.ejecutar(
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
```

- [ ] **Step 2: Verificar que el servidor arranca**

Run: `python manage.py check`
Expected: System check identified no issues.

- [ ] **Step 3: Commit**

```bash
git add xarxa/recurs/views.py
git commit -m "refactor(recurs): delegate recursCreateView to CrearRecursoConDebate use case"
```

---

## Task 11: Deduplicar patrones repetidos

**Files:**
- Create: `presentacion/middleware/celda_perfil.py`
- Create: `presentacion/context_processors/voted.py`
- Modify: `rusc/settings.py` (añadir middleware y context processor)
- Modify: `xarxa/post/views.py` (usar `request.celda`, `request.perfil_celda`, `voted_posts_ids`)
- Modify: `xarxa/etiqueta/views.py` (usar `request.celda`, voted)
- Modify: `cela/moderacioViews.py` (usar `request.celda`)

- [ ] **Step 1: Implementar CeldaYPerfilMiddleware**

```python
# presentacion/middleware/celda_perfil.py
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

        if request.user.is_authenticated():
            request.perfil_celda, _ = UserProfile.objects.get_or_create(
                user=request.user, cela=request.celda,
            )
        else:
            request.perfil_celda = None
        return None
```

- [ ] **Step 2: Implementar context processor voted_posts_ids**

```python
# presentacion/context_processors/voted.py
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
```

- [ ] **Step 3: Registrar middleware y context processor en settings.py**

En `rusc/settings.py`, añadir al final de `MIDDLEWARE_CLASSES`:

```python
'presentacion.middleware.celda_perfil.CeldaYPerfilMiddleware',
```

Y en `TEMPLATE_CONTEXT_PROCESSORS` (o el equivalente en Django 1.8):

```python
'presentacion.context_processors.voted.voted_posts_ids',
```

- [ ] **Step 4: Actualizar forum view para usar middleware**

En `xarxa/post/views.py`, función `forum` (líneas 18-52):

```python
def forum(request):
    cela = request.celda
    if cela is None:
        return redirect('auth_login')
    formEtqs = newEtiquetaForm(request.POST or None, request=request)
    posts = Post.with_votes.get_queryset().filter(pare=None, cela=cela.pk).exclude(moderacio='R')

    if formEtqs.is_valid():
        etqlist = request.POST.getlist('etiquetes', 0)
        pstlist = request.POST.getlist('post', 0)
        if type(etqlist) is list:
            if len(etqlist) > 0:
                from domain.etiqueta.servicios import obtener_o_crear_etiquetas
                from infraestructura.django.repositorios.etiqueta_repo import DjangoEtiquetaRepository
                etiqueta_ids = obtener_o_crear_etiquetas(etqlist, cela.pk, DjangoEtiquetaRepository())
                objPst = Post.objects.filter(pk=pstlist[0], cela=cela).first()
                objPst.etiquetes.add(*etiqueta_ids)
        formEtqs.data.clear()

    # 'voted' ahora viene del context processor automáticamente
    return render(request, "forum.html", {'posts': posts, 'formEtqs': formEtqs})
```

- [ ] **Step 5: Actualizar postView para usar middleware**

En `xarxa/post/views.py`, función `postView` (líneas 54-66):

```python
def postView(request, pkpost):
    cela = request.celda
    post = Post.with_votes.get_queryset().filter(pk=pkpost).exclude(moderacio='R').first()
    root = post.get_root_object()
    # 'voted' viene del context processor
    return render(request, "post.html", {'post': post, 'root': root})
```

- [ ] **Step 6: Verificar que el servidor arranca**

Run: `python manage.py check`
Expected: System check identified no issues.

- [ ] **Step 7: Commit**

```bash
git add presentacion/middleware/celda_perfil.py presentacion/context_processors/voted.py
git add rusc/settings.py xarxa/post/views.py
git commit -m "refactor(patterns): deduplicate get_cela, voted_list, and UserProfile patterns"
```

---

## Task 12: Ejecutar todos los tests y verificar criterio de salida

**Files:**
- No files to create/modify — solo verificación

- [ ] **Step 1: Ejecutar batería completa de tests del dominio**

Run: `python -m pytest tests/ -v`
Expected: Todos los tests PASS (al menos 20+ tests)

- [ ] **Step 2: Ejecutar check de Django**

Run: `python manage.py check`
Expected: System check identified no issues.

- [ ] **Step 3: Verificar criterio de salida de F2.0**

Checklist:
- [x] Al menos 3 casos de uso críticos migrados: `CrearPostConRecursos`, `ModerarContenido`, `CrearRecursoConDebate`
- [x] Capa de dominio establecida con al menos 2 repositorios: `DjangoMensajeRepository`, `DjangoRecursoRepository`, `DjangoEtiquetaRepository`
- [x] Batería de tests unitarios del dominio que corre sin Django
- [x] 3 patrones duplicados deduplicados: middleware celda/perfil, context processor voted, servicio etiquetas

- [ ] **Step 4: Actualizar roadmap — marcar F2.0 completada**

En `docs/roadmap.md`, marcar las subtareas 2.0.1–2.0.6 como completadas.
Dejar 2.0.7–2.0.10 como pendientes — se resolvieron parcialmente (recurs migrado = 2.0.7, signal convertido parcialmente) pero el extracto completo del modelo Post (2.0.8), la conversión completa de signals (2.0.9) y el saneamiento de templates (2.0.10) quedan para iteración posterior.

- [ ] **Step 5: Commit**

```bash
git add docs/roadmap.md
git commit -m "docs: update roadmap — F2.0 core criteria met, remaining tasks documented"
```

---

## Tareas no cubiertas (quedan para iteración posterior de F2.0)

Las siguientes subtareas del roadmap no están en este plan porque el criterio de salida de F2.0 se cumple sin ellas, y cada una es un plan independiente:

| Roadmap | Descripción | Por qué se pospone |
|---------|-------------|---------------------|
| 2.0.8 | Extraer responsabilidades del modelo Post fat | Requiere plan propio: separar árbol, ranking, suscripciones, participantes en 4 servicios de dominio. Es refactor puro sin vista nueva. |
| 2.0.9 | Convertir signal `post_post_save` en handler | Parcialmente resuelto (Task 8 lo elimina y el caso de uso lo reemplaza). Falta migrar `user_registered_callback`. |
| 2.0.10 | Sanear templates con N+1 | Requiere auditar cada template y añadir prefetch. Es trabajo de presentación, no de dominio. |
