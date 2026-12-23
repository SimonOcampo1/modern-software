---
title: Context engineering
unit: context-engineering
summary: Armar en cada paso lo que el modelo tiene delante: la menor cantidad de tokens con la mayor señal para la próxima decisión.
intro: El modelo solo sabe lo que está en su ventana en ese momento. Context engineering es diseñar ese contenido en cada paso de un sistema: qué instrucciones, qué herramientas, qué historial, qué documentos. La meta es la menor cantidad de tokens que alcance para que la próxima decisión salga bien. Es lo que reemplazó al prompting como habilidad central cuando los sistemas pasaron de una llamada a cientos.
requires: [ventana-de-contexto, system-prompt, tool-calling]
contrasts: []
see-also: [harness]
---
### De prompt a contexto

El prompting optimiza un texto que se escribe una vez. Funciona cuando el sistema es una sola llamada. Un agente hace cien llamadas, y en cada una la ventana tiene otra cosa: resultados nuevos de herramientas, errores, archivos leídos. Nadie escribe ese contenido a mano; lo arma el código que rodea al modelo. Diseñar ese código es context engineering.

### Qué entra en la ventana

- **Instrucciones:** el system prompt, escrito a la altura justa. Ni reglas rígidas para cada caso ni consignas tan vagas que no guían nada.
- **Herramientas:** cada definición ocupa tokens y cada herramienta de más es una opción más para equivocarse.
- **Historial:** lo que ya pasó en la conversación o en la tarea.
- **Conocimiento traído:** documentos, resultados de búsqueda, archivos.
- **Estado:** el plan, las notas, lo que falta hacer.

### La regla que ordena todo

La atención del modelo es un recurso finito. Cada token compite con los demás. Por eso la pregunta en cada paso no es qué más le puedo dar, sino qué puedo sacar sin que la decisión empeore.

### Las cuatro estrategias

Escribir afuera (memoria externa), seleccionar (recuperación, idealmente just-in-time), comprimir (compactación) y aislar (subagentes). Casi cualquier técnica de los agentes actuales es una de estas cuatro o una combinación.

### Un ejemplo

Un agente que arregla un bug en un repo grande. Versión mala: se le pega el repo entero en el prompt. Versión buena: recibe el reporte del bug, una instrucción corta y herramientas para buscar y leer archivos. Lee tres archivos, toma notas de lo que encontró, y cuando el historial crece se resumen las lecturas viejas. En el paso cuarenta su ventana sigue siendo chica y casi todo lo que hay en ella importa.
