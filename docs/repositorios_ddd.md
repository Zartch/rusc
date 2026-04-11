# Repositorios DDD — Protocols e implementaciones Django

## Propósito

Capa de acceso a datos del refactor DDD. Separa el dominio de la persistencia mediante Protocols (interfaces estructurales de Python) en `domain/` e implementaciones concretas en `infraestructura/django/repositorios/`.

## Archivos involucrados

| Archivo | Rol |
|---------|-----|
| `domain/mensaje/repositorio.py` | Protocol `IMensajeRepository` |
| `domain/recurso/repositorio.py` | Protocol `IRecursoRepository` |
| `domain/etiqueta/repositorio.py` | Protocol `IEtiquetaRepository` |
| `domain/etiqueta/servicios.py` | Servicio de dominio `obtener_o_crear_etiquetas` |
| `infraestructura/django/repositorios/mensaje_repo.py` | `DjangoMensajeRepository` (ORM) |
| `infraestructura/django/repositorios/recurso_repo.py` | `DjangoRecursoRepository` (ORM) |
| `infraestructura/django/repositorios/etiqueta_repo.py` | `DjangoEtiquetaRepository` (ORM) |
| `tests/domain/test_etiqueta_service.py` | Tests del servicio de etiquetas (sin Django) |

## Flujo de datos

Capa de aplicación → Protocol (domain/) → implementación Django (infraestructura/) → ORM → SQLite

Los Protocols no importan Django. Las implementaciones Django traducen entre modelos ORM y entidades Pydantic del dominio.

## Servicio `obtener_o_crear_etiquetas`

Recibe `list[str]` con PKs numéricas o nombres de etiqueta. Para cada elemento intenta resolverlo como PK existente en la celda; si falla (no existe o no es numérico), crea una etiqueta nueva con ese string como nombre. Retorna `list[int]` de IDs.

Reside en `domain/` porque es lógica de dominio pura — no depende de ninguna implementación concreta.

## Mapeo ORM ↔ entidades

### Mensaje ↔ Post
- `titulo` ↔ `titol`, `texto` ↔ `text`, `celda_id` ↔ `cela_id`, `padre_id` ↔ `pare_id`, `moderacion` ↔ `moderacio` (valor del Enum)

### Recurso ↔ Recurs
- `descripcion` ↔ `descripcio`, `celda_id` ↔ `cela_id`, `autor_id` ↔ `autor` (CharField), `adjunto_path` ↔ `adjunt.name`, `post_debate_id` ↔ `post_debat_id`

### Etiqueta ↔ Etiqueta
- `nombre` ↔ `nom`, `celda_id` ↔ `cela_id`

## Decisiones de diseño

- Se usan `typing.Protocol` en lugar de ABCs para evitar herencia y mantener duck typing estructural.
- `obtener_raiz` y `actualizar_num_comments_ancestros` recorren la cadena `pare` en memoria — aceptable dado que los hilos de RUSC son cortos.
- `autor` en `Recurs` es un `CharField`, por eso `DjangoRecursoRepository` hace `str(autor_id)` al guardar e `int(rec.autor)` al leer.

## Dependencias

- Tasks 2 y 3 (entidades y máquina de estados) deben existir antes de importar estos repositorios.
- Los tests del servicio de etiquetas usan `FakeEtiquetaRepo` y no requieren Django.
