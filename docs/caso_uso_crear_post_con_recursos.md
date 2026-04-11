# CrearPostConRecursosCasoDeUso

## Propósito

Caso de uso de aplicación que crea un `Mensaje` (post o respuesta) opcionalmente acompañado de recursos y etiquetas. Orquesta la persistencia, la resolución de etiquetas, la creación de posts de debate para recursos nuevos, la actualización de contadores y la publicación del evento de dominio.

## Archivos

- `aplicacion/casos_uso/crear_post_con_recursos.py` — implementación
- `tests/aplicacion/test_crear_post.py` — tests TDD con fakes

## Flujo de datos

```
ejecutar(titulo, texto, autor_id, celda_id, [padre_id, etiquetas, recursos])
  │
  ├─ Mensaje(Pydantic) — valida titulo ≤ 40 chars, texto no vacío
  ├─ IMensajeRepository.guardar(mensaje) → mensaje_id
  │
  ├─ [si etiqueta_nombres_o_ids]
  │    └─ obtener_o_crear_etiquetas() → etiqueta_ids
  │         └─ IMensajeRepository.agregar_etiquetas(mensaje_id, etiqueta_ids)
  │
  ├─ [para cada recurso con url]
  │    └─ IRecursoRepository.obtener_o_crear(celda_id, descripcion, url)
  │         ├─ [si fue_creado]
  │         │    ├─ Mensaje(titulo=url[:40], ...) — post de debate
  │         │    ├─ IMensajeRepository.guardar(post_debate) → post_debate_id
  │         │    └─ IRecursoRepository.asignar_post_debate(rec_id, post_debate_id)
  │         └─ acumula recurso_id
  │    └─ IMensajeRepository.agregar_recursos(mensaje_id, recurso_ids)
  │
  ├─ [si padre_id]
  │    └─ IMensajeRepository.actualizar_num_comments_ancestros(mensaje_id)
  │
  └─ EventDispatcher.publicar(MensajeCreado)
       → ResultadoCrearPost(mensaje_id, recurso_ids)
```

## Dependencias

- `domain.mensaje.entidades.Mensaje`
- `domain.mensaje.eventos.MensajeCreado`
- `domain.mensaje.repositorio.IMensajeRepository`
- `domain.recurso.repositorio.IRecursoRepository`
- `domain.etiqueta.repositorio.IEtiquetaRepository`
- `domain.etiqueta.servicios.obtener_o_crear_etiquetas`
- `infraestructura.eventos.dispatcher.EventDispatcher`

## Decisiones de diseño

- **titulo=url[:40]** para el post de debate del recurso: el validador de `Mensaje` rechaza títulos >40 chars. La URL se trunca silenciosamente porque el título es solo un identificador interno del post de debate.
- **Sin Django**: el caso de uso no importa nada de Django. Los repositorios se inyectan como protocolos.
- **ResultadoCrearPost** es un dataclass simple (no Pydantic) porque es un DTO de salida sin invariantes que validar.
- Los tests usan fakes en memoria, sin base de datos ni `manage.py`.
