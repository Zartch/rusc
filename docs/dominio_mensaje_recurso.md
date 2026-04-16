# Dominio: Mensaje y Recurso

## Propósito

Entidades de dominio puras (Pydantic BaseModel) que modelan el contenido principal de una celda. No importan Django. Testables sin base de datos.

## Archivos involucrados

| Archivo | Responsabilidad |
|---------|----------------|
| `domain/mensaje/entidades.py` | Entidad `Mensaje` con invariantes de título |
| `domain/mensaje/eventos.py` | Evento `MensajeCreado` (inmutable, frozen) |
| `domain/mensaje/repositorio.py` | Protocol `IMensajeRepository` |
| `domain/recurso/entidades.py` | Entidad `Recurso` con entradilla obligatoria |
| `domain/recurso/repositorio.py` | Protocol `IRecursoRepository` |

## Entidad Mensaje

Mapea al modelo Django `Post` (xarxa/post/models.py). Traduce nombres de catalán a español:

| Campo dominio | Campo Django | Notas |
|--------------|-------------|-------|
| `titulo` | `titol` | max 40 chars, no vacío |
| `texto` | `text` | sin límite |
| `autor_id` | `autor` (FK User) | int ID |
| `celda_id` | `cela` (FK Cela) | int ID |
| `padre_id` | `pare` (FK self) | None si es raíz |
| `moderacion` | `moderacio` | EstadoModeracion enum |
| `etiqueta_ids` | `etiquetes` (M2M) | list[int] |
| `recurso_ids` | `recursos` (M2M) | list[int] |

**Invariantes:**
- `titulo` no puede estar vacío ni superar 40 caracteres (mismo límite que `Post.titol`)
- `moderacion` por defecto `EN_TRAMITE`

## Entidad Recurso

Mapea al modelo Django `Recurs` (xarxa/recurs/models.py):

| Campo dominio | Campo Django | Notas |
|--------------|-------------|-------|
| `descripcion` | `descripcio` | título del recurso |
| `url` | `url` | puede ser vacío si hay adjunto |
| `entradilla` | `entradilla` | obligatorio, no vacío |
| `cuerpo` | `cuerpo` | opcional |
| `autor_id` | `autor` (CharField) | Django lo guarda como string |
| `celda_id` | `cela` (FK Cela) | int ID |
| `adjunto_path` | `adjunt` (FileField) | ruta relativa o None |
| `post_debate_id` | `post_debat` (FK Post) | ID del debate asociado |

**Invariantes:**
- `entradilla` no puede estar vacía
- Un recurso válido tiene al menos `url` o `adjunto_path` (no validado en dominio — se confía en la view)

## Evento MensajeCreado

```python
class MensajeCreado(DomainEvent):
    mensaje_id: int
    autor_id: int
    celda_id: int
    padre_id: int | None = None
    es_raiz: bool  # derivado automáticamente: padre_id is None
```

`es_raiz` se calcula en el `model_validator` — no puede estar desincronizado con `padre_id`.

**Handlers registrados:** notificar suscriptores (en presentacion/views, no en dominio).

## Repositorios (Protocols)

`IMensajeRepository` y `IRecursoRepository` definen la interfaz que la infraestructura implementa. Las implementaciones Django viven en `infraestructura/django/repositorios/`.

**Nota de diseño pendiente (ver problemas_conocidos.md DEBT-DDD-001):** `actualizar_num_comments_ancestros` está en `IMensajeRepository` pero conceptualmente debería ser un handler del evento `MensajeCreado`, no una responsabilidad del repositorio. Se migrará cuando se complete el caso de uso `CrearPostConRecursos`.
