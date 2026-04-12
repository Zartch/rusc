# Roadmap

> Este archivo documenta el estado conocido del proyecto y las áreas pendientes.
> Actualizar cuando se completen hitos o cambien prioridades.

## Fase 0 — Núcleo Funcional ✅ (completado)

El MVP está implementado. Incluye:

- [x] Sistema de celas (espacios colaborativos, tipos público/privado/supervisado)
- [x] Posts con árbol de hilos, votación y ranking estilo Hacker News
- [x] Recursos (archivos hasta 5 MB, URLs, con entradilla y cuerpo)
- [x] Sistema de etiquetas con tesauro ontológico (jerarquía, sinónimos, antónimos, asociativas)
- [x] Perfiles de usuario con suscripciones y tipos de notificación
- [x] Fichas de datos estructurados (plantillas con campos obligatorios)
- [x] Mensajería privada entre usuarios
- [x] Notificaciones en tiempo real
- [x] Sistema de moderación (3 estados en posts, recursos y etiquetas)
- [x] Búsqueda, FAQ, mapa, resúmenes
- [x] Autenticación via django-allauth

---

## Fase 1 — Refinamiento de Funcionalidades ✅ (completado)

Mejoras y ajustes sobre el núcleo existente:

- [x] Etiquetas de xzona excluidas de la creación de recurso
- [x] Título de nuevo debate
- [x] Descripción en fichas
- [x] Clarificación del flujo de creación de recurso
- ~~Revisión de cobertura de tests~~ → absorbido en Fase 2.0 (cada caso de uso migrado incluye sus tests)
- ~~Documentación de vistas y formularios~~ → absorbido en Fase 2.0 (documentar vista actual como paso previo a cada migración)

---

## Fase 2 — Diseño e Implementación Conceptual 🧠

Las decisiones de diseño están tomadas (ver `vision.md` § Primitivos Conceptuales y `arquitectura.md` § Arquitectura Objetivo). Esta fase las materializa en código. **Precede a cualquier modernización técnica**: no tiene sentido migrar Django antes de saber qué modelos deben sobrevivir a la migración.

### 2.0 Refactor a Arquitectura por Capas (Strangler Fig) ✅ (criterio de salida alcanzado)

**Precede a 2.1–2.5.** Añadir ciclo de vida, `DocumentoCelda`, tesauro LLM, etc. sobre views ya sucias significaría empeorar la deuda técnica. Primero se establece la capa, después se construyen las nuevas features dentro de ella. Ver `arquitectura.md` § Arquitectura por Capas y `auditoria_logica_vistas.md` para el diagnóstico completo.

**Definición de "hecho" por caso de uso migrado:** cada migración incluye (1) documentación de la vista/módulo actual en `docs/`, (2) caso de uso en la nueva arquitectura, y (3) tests unitarios del dominio sin Django. Tests y docs que antes estaban en Fase 1 se absorben aquí como parte integral de cada tarea.

- [x] **2.0.1** Crear estructura de carpetas: `domain/`, `aplicacion/`, `infraestructura/`, `presentacion/`
- [x] **2.0.2** Definir interfaces base del dominio (`Protocol`/`ABC` para repositorios) y convención de entidades Pydantic
- [x] **2.0.3** Configurar dispatcher de eventos de dominio (`infraestructura/eventos/`) + `IEventDispatcher` Protocol
- [x] **2.0.4** Primer caso de uso completo como plantilla: `CrearPostConRecursosCasoDeUso`
  - Entidades `Mensaje`, `Recurso` con Pydantic
  - `IMensajeRepository`, `IRecursoRepository` en dominio
  - `DjangoMensajeRepository`, `DjangoRecursoRepository` en infraestructura
  - Evento `MensajeCreado` + `actualizar_num_comments_ancestros` en repo
  - View `xarxa/post/views.py` refactorizada para llamarlo
  - Tests unitarios del caso de uso sin levantar Django (30 tests, 0 Django)
- [x] **2.0.5** Migrar `cela/moderacioViews.py` → `ModerarContenidoCasoDeUso` con máquina de estados en `domain/moderacion/maquina_estados.py`
- [x] **2.0.6** Deduplicar los 3 patrones repetidos identificados en la auditoría:
  - `obtener_o_crear_etiquetas` service en `domain/etiqueta/servicios.py`
  - Context processor `voted_posts_ids` en `presentacion/context_processors/voted.py`
  - Middleware `CeldaYPerfilMiddleware` en `presentacion/middleware/celda_perfil.py`
- [x] **2.0.7** Migrar `xarxa/recurs/views.py` → `CrearRecursoConDebateCasoDeUso`
- [ ] **2.0.8** Extraer responsabilidades del modelo `Post` fat: árbol, ranking, suscripciones, participantes (ver `auditoria_logica_vistas.md` § Modelo Post)
- [ ] **2.0.9** Convertir signal `user_registered_callback` en handler de evento (`post_post_save` ya eliminado en 2.0.4)
- [ ] **2.0.10** Sanear templates con N+1 (prefetch desde casos de uso, calcular `is_moderator` como booleano)

**Criterio de salida de 2.0:** ✅ 3 casos de uso críticos migrados, capa de dominio con 3 repositorios implementados, 30 tests unitarios del dominio sin Django. Las subtareas 2.0.8–2.0.10 quedan para la siguiente iteración — no bloquean el criterio de salida.

### 2.1 Tipos y ciclo de vida de celda
- [ ] Añadir campo `tipo_celda` (`pregunta` / `problema`) en modelo `Cela`
- [ ] Añadir campo `fase` con cinco estados (G/A/C/Z/R) en modelo `Cela`
- [ ] UI de transición entre fases (acción de moderador)
- [ ] Reflejar fase actual en portada

### 2.2 Documento de Celda
- [ ] Crear modelo `DocumentoCelda` con tipos `estado` / `bitacora` / `sintesis_temporal` / `personalizado`
- [ ] Historial de revisiones para tipo `estado`
- [ ] Trazabilidad de autor (`humano` / `llm`) en todos los tipos
- [ ] Flujo de propuesta → aprobación del moderador
- [ ] Integración en la portada de la celda
- [ ] Reemplazo gradual de `xarxa/resums/` por este primitivo

### 2.3 Moderación configurable por celda
- [ ] Añadir flags `modera_posts`, `modera_recursos`, `modera_etiquetas`, `modera_documentos` en `Cela`
- [ ] Adaptar el flujo de moderación para respetar esos flags
- [ ] UI de configuración para moderadores

### 2.4 Tesauro automático por LLM (experimental)
- [ ] Proceso que propone relaciones de Tesauro a partir del uso real
- [ ] Flag `generado_por_llm` en modelo `Tesauro`
- [ ] UI para corrección manual con prioridad sobre lo generado

### 2.5 Integración LLM para propuesta de resúmenes
- [ ] Endpoint que genera propuesta de `DocumentoCelda` a partir de criterios (rango de fechas, usuarios, etiquetas)
- [ ] Cola de propuestas pendientes de aprobación
- [ ] Elección de proveedor LLM (a decidir)

---

## Fase 3 — Seguridad y Configuración ⚠️ (bloqueante para producción)

Sin esto el proyecto no debería desplegarse en un entorno real:

- [ ] Mover `SECRET_KEY`, credenciales SMTP y reCAPTCHA a variables de entorno (`.env`)
- [ ] Separar configuración dev/prod (`settings_dev.py` / `settings_prod.py` o `python-decouple`)
- [ ] `DEBUG = False` en producción
- [ ] Revisar y limpiar historial git si las credenciales ya están commiteadas (ver DEBT-002, DEBT-003)

---

## Fase 4 — Infraestructura de Producción

Necesaria para despliegue real con carga de usuarios:

- [ ] Migrar base de datos de SQLite a PostgreSQL
- [ ] Configurar servidor web (Nginx + Gunicorn o uWSGI)
- [ ] Gestionar `rerank.py` con `supervisor` o `systemd` (o retirarlo si se decide no premiar recencia)
- [ ] Configurar almacenamiento de media en servicio externo (S3 o similar) si escala
- [ ] HTTPS / certificado SSL

---

## Fase 5 — Modernización del Stack (largo plazo)

- [ ] Migración Django 1.8 → 3.2 LTS o 4.2 LTS
  - Requiere revisar: migraciones, managers, `urls.py` (`url()` → `path()`), middleware
  - django-allauth, django-tables2 y django-notifications-hq tienen versiones compatibles con Django 4
- [ ] Evaluar sustitución de Django Templates por frontend desacoplado si el equipo crece
- [ ] Colapso de las 11 apps actuales a los 5 primitivos objetivo (ver `arquitectura.md` § Horizonte de Colapso)

---

## Fase 6 — Coexistencia Humano-IA (horizonte)

Una vez todo lo anterior esté estable. Ver `vision.md` § Visión de Futuro.

- [ ] Usuarios-agente IA registrados como participantes de primera clase
- [ ] Moderación automática asistida por LLM con justificación auditable
- [ ] Tres roles mixtos (moderador / creador / lurker) compartidos entre humanos e IA
- [ ] Sistema de trazabilidad exhaustivo: toda acción IA distinguible de la humana

---

## Dependencias entre Fases

```
Fase 0 ✅ → Fase 1 ✅ → Fase 2 → Fase 3 → Fase 4 → Fase 6
                          ↓        ↑
                       Fase 5 ─────┘
```

- **Fase 1** completada; sus pendientes (tests + docs) absorbidos en Fase 2.0.
- **Fase 2** (diseño conceptual) precede a todo lo técnico: define qué modelos hay que migrar.
- **Fase 3** (seguridad) es bloqueante para cualquier despliegue.
- **Fase 5** (modernización Django) puede ejecutarse en paralelo a Fase 4 una vez terminada la 2.
- **Fase 6** (humano-IA) requiere la plataforma estable y segura.
