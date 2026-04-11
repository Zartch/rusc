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

## Forms
- `RecursForm` — campos: descripcio, url, entradilla, adjunt

## Caso de uso DDD: CrearRecursoConDebateCasoDeUso

**Archivo:** `aplicacion/casos_uso/crear_recurso_con_debate.py`

**Flujo de datos:**
1. Recibe descripcion, url, entradilla, autor_id, celda_id (+ opcionales: cuerpo, adjunto_path, etiqueta_nombres_o_ids)
2. Crea `Mensaje` como post de debate — titulo truncado a 40 chars (invariante de dominio)
3. Persiste el Mensaje via `IMensajeRepository.guardar()` → obtiene `post_debate_id`
4. Crea `Recurso` con `post_debate_id` ya asignado
5. Persiste el Recurso via `IRecursoRepository.guardar()` → obtiene `recurso_id`
6. Llama `IMensajeRepository.agregar_recursos(post_debate_id, [recurso_id])` — enlace bidireccional
7. Llama `IRecursoRepository.asignar_post_debate(recurso_id, post_debate_id)` — confirma la FK
8. Si hay etiquetas: resuelve via `obtener_o_crear_etiquetas()` → `IRecursoRepository.agregar_etiquetas()`
9. Publica `MensajeCreado(es_raiz=True)` via `EventDispatcher`
10. Retorna `ResultadoCrearRecurso(recurso_id, post_debate_id)`

**Retorno:** `ResultadoCrearRecurso` (dataclass con recurso_id y post_debate_id)

**Dependencias inyectadas:** IMensajeRepository, IRecursoRepository, IEtiquetaRepository, EventDispatcher

**Decisiones de diseño:**
- El post debate se crea antes que el recurso para poder asignar `post_debate_id` al construir `Recurso`. Esto introduce una inconsistencia temporal si falla la creación del recurso (mismo problema que la vista Django original, sin transacción atómica).
- El titulo del post debate se trunca a 40 chars en el caso de uso, no en el dominio — el validador de `Mensaje.titulo` rechazaría strings más largos.
- `url` puede ser vacío si hay `adjunto_path`.

## Problemas detectados
- `recursCreateView`: creación en cascada Post+Recurs sin transacción. Si falla la creación del Recurs, queda un Post huérfano.
- Usa `MultiValueDictKeyError` como control de flujo en vez de `request.FILES.get('adjunt')`.
- Patrón etiqueta get-or-create duplicado (88-102).
- `request.REQUEST` obsoleto en Django >= 1.9.

## Decisiones de diseño no obvias
- Cada recurso tiene un post de debate asociado automáticamente (`post_debat`).
- La ficha (idficha) se recibe por `request.REQUEST` para determinar qué campos mostrar en el form.
