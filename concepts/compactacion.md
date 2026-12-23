---
title: Compactación
unit: context-engineering
summary: Cuando la ventana se llena, resumir lo que pasó y seguir con el resumen en lugar del historial completo.
intro: Compactar es reemplazar el historial largo de una tarea por un resumen y seguir trabajando desde ahí. Es la técnica más directa contra el context rot en tareas largas. El arte está en qué se guarda y qué se tira, porque lo que se tira no vuelve.
requires: [context-engineering, context-rot]
contrasts: []
see-also: [memoria-externa]
---
### Dos niveles

- **Podar resultados de herramientas.** La forma más segura. Un archivo que se leyó hace treinta pasos ya cumplió su función; se reemplaza su contenido por una línea que diga qué se leyó. Si hace falta, se vuelve a leer.
- **Resumir la conversación.** El modelo escribe un resumen de lo hecho, las decisiones tomadas, los problemas abiertos y lo que sigue. La conversación nueva arranca con ese resumen.

### Qué guardar

Decisiones y su porqué, archivos tocados, errores sin resolver, el plan pendiente. Lo que se puede tirar: salidas de herramientas ya procesadas, intentos fallidos cuyo aprendizaje ya quedó anotado, exploración que no llevó a nada.

### El riesgo

Todo resumen pierde. Lo peligroso es el detalle que parecía menor y resulta clave más adelante. Por eso conviene empezar con un resumen que recupere mucho y recortar después, mirando casos reales donde se perdió algo.

### Compactar o empezar de nuevo

Si el contexto está envenenado, compactar arrastra el error al resumen. En ese caso es mejor una sesión nueva con una consigna escrita a mano que diga dónde quedó la tarea. Muchas personas que trabajan con agentes de código lo hacen así: escriben una nota de traspaso, limpian y siguen.
