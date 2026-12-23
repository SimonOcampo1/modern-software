---
title: Context engineering
order: 5
summary: Decidir qué entra en la ventana del modelo en cada paso, y qué queda afuera.
tools-as-of: diciembre de 2026
---
## Núcleo

Un modelo no recuerda nada entre llamadas. Todo lo que sabe de tu tarea es lo que está en su ventana de contexto en ese momento: el system prompt, las herramientas disponibles, el historial, los documentos que se trajeron y los resultados de cada herramienta que ya corrió. **Context engineering** es el trabajo de armar esa ventana en cada paso. El prompting pregunta cómo escribir una instrucción; el context engineering pregunta qué tiene que estar delante del modelo para que la siguiente decisión salga bien.

La disciplina existe por un dato incómodo: más contexto no es mejor contexto. A medida que la ventana se llena, el modelo recupera peor lo que tiene adentro (*context rot*), atiende menos a lo que quedó en el medio (*lost in the middle*) y empieza a confundirse con herramientas que sobran o con información que se contradice. La ventana es un presupuesto. Cada token que entra compite por la atención del modelo con todos los demás.

### El problema que resuelve

Un agente que trabaja durante cien pasos acumula historial, salidas de herramientas y errores viejos. Si nadie lo poda, en el paso ochenta el modelo razona sobre una pila de ruido. Lo que hace el context engineering es mantener esa ventana chica y con señal alta durante toda la tarea, no solo en el primer prompt.

### La arquitectura: cuatro movimientos

Casi todas las técnicas caen en uno de cuatro movimientos:

1. **Escribir afuera.** Guardar lo que importa fuera de la ventana (notas, archivos, una lista de tareas) para recuperarlo después. Es la *memoria externa*.
2. **Seleccionar.** Traer solo lo relevante en el momento en que hace falta. Puede ser una búsqueda previa, como en RAG, o el propio agente buscando con herramientas: *recuperación just-in-time*.
3. **Comprimir.** Resumir o descartar lo que ya cumplió su función: historial viejo, salidas largas de herramientas. Es la *compactación*.
4. **Aislar.** Darle a una subtarea su propia ventana limpia y recibir de vuelta solo el resultado. Es el *aislamiento de contexto*, con subagentes.

A esto se suma una restricción de ingeniería que atraviesa a los cuatro: el *prompt caching*. Si el principio de la ventana no cambia entre llamadas, el proveedor reutiliza el cálculo y cobra mucho menos. Eso empuja a diseñar contextos que crecen por el final y no se reescriben por el medio.

### Los trade-offs

- **Precargar o buscar.** Meter todo al principio es simple y rápido, pero llena la ventana. Buscar a demanda mantiene la ventana chica, pero cada búsqueda cuesta un paso y el agente puede no buscar lo que necesitaba.
- **Comprimir pierde.** Todo resumen descarta algo. El riesgo es tirar el detalle que en el paso ochenta resultaba clave. Se compacta lo que ya se usó, no lo que todavía se va a necesitar.
- **Aislar corta el hilo.** Un subagente con ventana limpia no ve las decisiones implícitas del padre. Funciona para leer e investigar; para escribir sobre el mismo estado suele romper la coherencia.
- **Estabilidad contra frescura.** El caché premia un prefijo que no cambia; la tarea pide información nueva. La salida habitual es contexto que solo se agrega al final.

### Cómo se lee esta unidad

Empezá por *Context engineering* y *Context rot*, que explican el porqué. *Lost in the middle* y *Fallas de contexto* muestran cómo se rompe. Las otras cinco son las herramientas para evitarlo: memoria externa, recuperación just-in-time, compactación, aislamiento y prompt caching.

## Herramientas

Lo que implementa estas ideas hoy. Esta sección vence rápido: la fecha de arriba dice cuándo se escribió.

- **Agentes de código con compactación automática.** Claude Code, Codex CLI y otros resumen la conversación cuando la ventana se acerca al límite y ofrecen hacerlo a mano (en Claude Code, `/compact`). Es compactación aplicada a una sesión de programación.
- **Archivos de instrucciones del repo.** `AGENTS.md` y `CLAUDE.md` son contexto permanente que el agente carga al entrar a un proyecto. Es la parte del contexto que vos escribís una vez y se reutiliza en cada sesión.
- **Skills.** Instrucciones y scripts que el agente ve primero solo como un nombre y una línea de descripción, y carga completos cuando la tarea los pide. Recuperación just-in-time aplicada a capacidades.
- **Subagentes.** Claude Code, el SDK de agentes de Anthropic, LangGraph y OpenAI Agents SDK permiten lanzar agentes hijos con ventana propia que devuelven un resumen.
- **Herramientas de memoria.** Las APIs de los grandes proveedores ofrecen una herramienta de memoria basada en archivos y edición de contexto que borra resultados viejos de herramientas. LangGraph y Letta guardan memoria entre sesiones.
- **Prompt caching.** Anthropic lo pide con puntos de corte explícitos; OpenAI y Google lo aplican solo sobre prefijos repetidos. En los tres casos los tokens leídos desde el caché cuestan una fracción del precio normal.
- **Model Context Protocol.** El estándar para conectar herramientas y datos a un agente. Cada servidor MCP que se conecta suma definiciones de herramientas a la ventana, así que conectar de más también es un problema de contexto.

## Proyecto

**Un agente de investigación que no se pierde en el paso cincuenta.**

Construí un agente que responde preguntas sobre un repo o una carpeta de documentos grande (más grande que la ventana). Empezá con la versión ingenua y medí; después agregá una técnica por vez y volvé a medir.

1. **Versión ingenua.** Concatená todos los archivos que entren y preguntá. Anotá aciertos sobre 20 preguntas con respuesta conocida, tokens por pregunta y latencia.
2. **Just-in-time.** Sacá los archivos del prompt y dale tres herramientas: listar, buscar con grep y leer un archivo. Medí lo mismo.
3. **Memoria externa.** Agregale una herramienta para escribir notas en un archivo `notas.md` que se vuelve a cargar en cada paso. Probalo en preguntas que piden juntar datos de varios archivos.
4. **Compactación.** Cuando el historial pase cierto tamaño, reemplazá las salidas viejas de herramientas por una línea que diga qué se leyó. Compará el acierto antes y después.
5. **Aislamiento.** Para preguntas que tocan varias áreas, lanzá un subagente por área y quedate solo con sus resúmenes.
6. **Caché.** Ordená el prompt para que la parte fija vaya primero y activá el caché. Compará el costo.

**Qué tenés que poder explicar al terminar:** qué técnica movió más el acierto, cuál bajó más el costo, y en qué preguntas la compactación tiró algo que hacía falta.
