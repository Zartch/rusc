## Idioma

- **Respuestas**: español
- **Código fuente**: inglés (variables, funciones, clases, comentarios inline)
- **UI / strings visibles al usuario**: español
- **Documentación en `docs/`**: español

## Convenciones de Código

- **Archivos**: `snake_case` (ej: `home_screen.tsx`, `auth_service.ts`)
- **Clases / Componentes**: `PascalCase` en código, `snake_case` en nombre de archivo
- `.tsx` para componentes React con JSX, `.ts` para lógica pura
- Single quotes, trailing commas, sin paréntesis en arrow functions de un parámetro
- Sin `any` implícito — tipar siempre en los bordes del sistema (API responses, storage)


## Comportamiento del Agente

Estas reglas sobrescriben el comportamiento por defecto:

- **No hagas nada que no se haya pedido**: sin refactors de código cercano, sin features extras, sin "mientras estoy aquí también...".
- **No añadas comentarios** a código que no modificaste.
- **No resumas lo que acabas de hacer** al final de la respuesta. El usuario puede leer el diff.
- **No crees archivos** a menos que sean estrictamente necesarios. Prefiere editar lo existente.
- **Antes de modificar código que no has leído**, léelo. No proponer cambios sobre código desconocido.
- **En planes de implementación**, indica explícitamente qué fases son `[SECUENCIAL]` y cuáles `[PARALELO]`. Si hay más de 3 fases, añade un diagrama de dependencias.


## Protocolo de Documentación

OBLIGATORIO al crear o modificar funcionalidad:

1. Crear o actualizar un archivo en docs/ que documente la funcionalidad: propósito, flujo de datos, archivos involucrados, decisiones de diseño, dependencias.
2. Referenciar el doc en la tabla de abajo si es nuevo.
3. Actualizar docs/problemas_conocidos.md si se resuelve o introduce deuda técnica.

Formato del doc: orientado a que Claude Code entienda la funcionalidad rápidamente sin leer todo el código. No es para humanos — es para reducir tokens en próximas sesiones. Un doc bien escrito debe ser suficiente para operar sin releer el código fuente.

Cuándo no hace falta doc: cambios puramente de estilo, correcciones de typos, o modificaciones triviales que no alteran el flujo o la arquitectura.

## Protocolo de Commits

- Mensajes en inglés, formato `tipo(scope): descripción` (conventional commits)
- Tipos: `feat`, `fix`, `refactor`, `docs`, `test`, `chore`
- No commitear sin que el usuario lo pida explícitamente

## Documentación Extendida

| Documento                    | Contenido                                                      |
|------------------------------|----------------------------------------------------------------|
| docs/vision.md               | Visión del proyecto, filosofía, público objetivo               |
| docs/arquitectura.md         | Estructura de carpetas, patrones, flujo de datos, tecnologías  |
| docs/roadmap.md              | Fases de desarrollo con hitos                                  |
| docs/problemas_conocidos.md  | Bugs activos y deuda técnica                                   |
| docs/caso_uso_crear_post_con_recursos.md | Caso de uso CrearPostConRecursos: flujo, dependencias, decisiones |
