---
title: Aislamiento de contexto
unit: context-engineering
summary: Darle a una subtarea su propia ventana limpia y recibir de vuelta solo el resultado condensado.
intro: Algunas subtareas ensucian mucho el contexto: leer cincuenta archivos para encontrar uno, explorar tres caminos para elegir el mejor. Si eso pasa en un contexto aparte, el agente principal recibe solo la conclusión. Es la estrategia de aislar, y su forma más común son los subagentes.
requires: [context-engineering]
contrasts: []
see-also: [subagentes, compactacion]
---
### Cómo funciona

El agente principal delega: escribe una consigna y lanza un subagente con ventana propia. El subagente explora, lee y prueba. Al terminar devuelve un resumen de mil o dos mil tokens. Los cientos de miles que usó para llegar ahí nunca tocan la ventana del principal.

### Cuándo conviene

- Búsquedas e investigaciones amplias, donde casi todo lo que se lee se descarta.
- Partes independientes de una tarea que pueden ir en paralelo.
- Verificaciones: un revisor con contexto limpio ve cosas que el autor ya no ve.

### Cuándo no

El subagente no ve las decisiones implícitas del principal: por qué se eligió tal enfoque, qué se descartó. Cognition lo mostró con un ejemplo: dos subagentes construyen partes de un juego por separado y salen con estilos incompatibles. Para tareas que escriben sobre el mismo estado, un solo agente con buen manejo de contexto suele ser más confiable. La versión que funciona: varios agentes leen y opinan, uno solo escribe.

### El costo

Más tokens en total (cada subagente arranca de cero) y más latencia si no se paraleliza. A cambio, el principal mantiene la ventana chica durante toda la tarea.

### La consigna es todo

El subagente sabe solo lo que dice su consigna. Una consigna de una línea produce un resultado de una línea, a menudo equivocado. Hay que escribirla como para alguien que llega sin saber nada: objetivo, contexto, qué devolver y en qué formato.
