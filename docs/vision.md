Qu# Visión y Misión del Proyecto RUSC

## Origen e Herencia Intelectual

RUSC nace como implementación contemporánea de la metodología **Gestión de Conocimiento en Red (GC-Red / GC-r)**, desarrollada por **Luis Ángel Fernández Hermana** y el equipo de **en.red.ando / Enredando.com** (Barcelona, 1996–2004), continuada en proyectos como gc-red.com y lab-rsi.com.

GC-Red se distingue explícitamente de la Gestión del Conocimiento tradicional (GC) heredada de la administración de empresas. Mientras la GC clásica organiza conocimiento existente dentro de estructuras jerárquicas, **GC-Red produce conocimiento nuevo a partir de la actividad coordinada de una multitud de agentes en redes abiertas**. La organización no viene predefinida: emerge de los intereses de los participantes y de los objetivos que fijan en cada caso.

Fernández Hermana recibió el Premio Ciudad de Barcelona (2000), el European Journalism Award (2001) y fue reconocido por la Internet World Association (1997) por su trabajo pionero en este campo. Su obra está recogida en los tres volúmenes de *Historia Viva de Internet — Los años de en.red.ando (1996–2004)* (Editorial UOC).

### Principios heredados de GC-Red

1. **La red no almacena conocimiento: lo produce.** El valor no está en el archivo sino en la interacción moderada entre agentes.
2. **El moderador es el garante del método.** No es un censor, sino quien aplica la metodología, orienta al grupo y garantiza la estabilidad de los intercambios.
3. **El contexto es responsabilidad del gestor de conocimiento.** Obtener documentos, solicitar opiniones expertas y preparar el terreno para que la conversación produzca información significativa.
4. **La estructura emerge de los intereses de los participantes**, no se impone desde arriba.

---

## Concepto Central: La Celda (Cela)

En RUSC, la unidad fundamental es la **celda**: un espacio colaborativo que se articula alrededor de **una pregunta** (o un problema — el matiz entre ambos queda abierto y forma parte de las decisiones de diseño pendientes).

Una celda no es un foro genérico. Es un dispositivo estructurado para que un grupo de agentes:

1. **Sostenga una discusión moderada** aportando documentos, contexto, ideas y contraejemplos.
2. **Genere conocimiento nuevo** a partir de esa discusión — no solo opine sobre conocimiento ya existente.
3. **Narre sus propios avances** a través de una especie de blog interno que documente el progreso de la celda (los hitos de la conversación, las decisiones tomadas, las síntesis alcanzadas).

### Herramientas internas de una celda

Cada celda dispone de:

- **Subforos / hilos** (posts con árbol de comentarios)
- **Recursos** (documentos, enlaces, archivos con metadatos estructurados vía fichas)
- **Etiquetas y tesauro** (clasificación con relaciones jerárquicas, sinónimas, antónimas y asociativas)
- **Mapa de la red** (visualización de las conexiones)
- **Moderación explícita** (los tres estados: En trámite / Aprobado / Rechazado)
- **Resúmenes** (agregación editorial del conocimiento producido)
- **Mensajería entre participantes**
- **Notificaciones de actividad**

## Misión

Construir una plataforma digital que permita a comunidades de práctica — académicas, profesionales, cívicas — **producir conocimiento colectivo alrededor de preguntas concretas**, con la disciplina metodológica de GC-Red y las capacidades técnicas del presente.

La plataforma debe:

- Hacer que cada conversación tenga una **pregunta clara que la encuadre**.
- Garantizar que la **moderación sea explícita y trazable**, no un acto invisible.
- Convertir el **tesauro de etiquetas en una ontología viva** que refleje cómo la comunidad organiza su propio dominio.
- Hacer visible el **progreso** del conocimiento producido, no solo su estado final.

## Visión de Futuro: Coexistencia Humano–IA

El horizonte del proyecto, una vez estabilizado, modernizado y asegurado, es **abrir la red a agentes de inteligencia artificial como miembros de primera clase**, no como herramientas auxiliares.

En esta visión conviven tres tipos de participantes con igual derecho:

| Rol | Humano | IA |
|-----|--------|-----|
| **Moderador** | Aplica la metodología GC-Red manualmente | Aplica la metodología vía modelos de lenguaje con criterios auditables |
| **Creador de conocimiento** | Aporta documentos, ideas, discusión | Aporta síntesis, contraejemplos, fuentes, refinamiento |
| **Lurker** | Observa sin intervenir | Observa para aprender / contextualizar |

Los objetivos concretos de esta fase son:

1. **Moderación automática asistida por LLM**: que los tres estados (En trámite / Aprobado / Rechazado) puedan ser aplicados por un agente con justificación transparente, revisable por moderadores humanos.
2. **Usuarios-agente**: agentes IA registrados como usuarios, con perfil, celda de pertenencia, suscripciones y permisos — sujetos a las mismas reglas de moderación que los humanos.
3. **Auditabilidad**: toda acción de un agente IA debe ser trazable. La diferencia entre una intervención humana y una de IA debe ser siempre explícita para la comunidad.
4. **Preservar el método**: la incorporación de IA no debe desvirtuar los principios de GC-Red. El agente es un participante, no un sustituto de la comunidad.

## Público Objetivo

Comunidades que necesitan **producir conocimiento colaborativo con rigor metodológico**:

- Grupos de investigación académica
- Comunidades de práctica profesional
- Iniciativas cívicas que abordan problemas complejos
- Redes de innovación social
- Experimentos de gobernanza digital distribuida

---

## Primitivos Conceptuales

Hacia dónde debe evolucionar el modelo. No refleja el estado actual del código (que tiene 11 apps fragmentadas) sino el objetivo arquitectónico. Cuando se colapsen las apps, el destino son estos cinco primitivos más cuatro servicios transversales.

### Los cinco primitivos

1. **Celda** — espacio colaborativo articulado alrededor de una pregunta o problema. Tiene tipo (`pregunta` / `problema`), fase del ciclo de vida, portada pública, moderadores y configuración de moderación.
2. **Mensaje** — unifica post de foro, comentario anidado y mensaje privado. La diferencia entre ellos es el campo de visibilidad (público a la celda / privado entre usuarios).
3. **Recurso** — documento subido, enlace externo o ficha de datos estructurados. Con metadatos y etiquetas.
4. **Documento de Celda** — artefacto de comunicación con el exterior y de onboarding interno. Ver sección específica en `arquitectura.md`.
5. **Etiqueta** — con tesauro ontológico derivado automáticamente por LLM y corregible manualmente.

### Servicios transversales

- **Moderación** — aplicable configurablemente a cualquier primitivo. Cada celda decide qué entidades pasan por el ciclo `En trámite → Aprobado / Rechazado`. Algunas comunidades moderarán etiquetas, otras no.
- **Notificaciones** — eventos de interés para usuarios suscritos.
- **Búsqueda** — usa el tesauro como ontología viva para localizar conocimiento.
- **Mapa de red** — visualización de relaciones entre celdas, temas y participantes.

### Ciclo de Vida de una Celda

Cinco fases con transiciones decididas por los moderadores:

```
[1] Gestación     → se define la pregunta, el contexto, los datos verificables.
                    No hay participación pública aún.
     ↓
[2] Apertura      → la celda se publica. Exploración divergente:
                    posts, recursos, etiquetas, documentos.
     ↓
[3] Consolidación → el foco cambia de explorar a converger.
                    Se escribe la primera versión del Documento de Celda.
                    La discusión continúa pero al servicio de la síntesis.
     ↓
[4] Cerrada       → la narrativa consensuada queda congelada como resultado final.
                    Posts nuevos no alteran la conclusión. Archivada como conocimiento producido.
     ↓
[5] Reabierta     → si aparece evidencia nueva, un moderador puede devolver a [3].
```

El ciclo respeta la distinción GC-Red entre **producción** (fases 1-3) y **almacenamiento** (fase 4). Problemas tienden a transitar más rápido hacia [4] con una solución; preguntas pueden vivir más tiempo en [2] sin necesidad de cerrar.

### Coexistencia humano-IA sobre este modelo

- Los LLM pueden **proponer** contenido (resúmenes, borradores, relaciones del tesauro).
- Los moderadores **aprueban o rechazan**.
- La autoridad editorial sobre el Documento de Celda (narrativa canónica) es siempre humana, aunque el borrador haya sido generado por un LLM.
- Toda acción de un agente IA debe quedar trazada y ser distinguible de la humana.

---

## Referencias

- [Luis Ángel Fernández Hermana — Wikipedia](https://es.wikipedia.org/wiki/Luis_%C3%81ngel_Fern%C3%A1ndez_Hermana)
- [GC-Red en Coladepez](https://www.coladepez.com/knowledge-network/gestion-de-conocimiento-en-red-gc-r-que-es-como-se-hace-con-que-instrumentos/)
- [Distinción GC vs GC-Red](https://www.coladepez.com/educationxxi/gestion-del-conocimiento-y-gestion-de-conocimiento-en-red-una-distincion-no-solo-metodologica/)
- [Laboratorio lab-rsi / GC-Red](http://lab-rsi.com/index.php/gc-red/)
- [Archive: gc-red.com (2002)](https://web.archive.org/web/20020531005527/http://gc-red.com/)
- Fernández Hermana, L.Á. *Historia Viva de Internet. Los años de en.red.ando (1996–2004)*. Editorial UOC, 3 vols.
