---
title: Prompt caching
unit: context-engineering
summary: Si el principio de la ventana se repite entre llamadas, el proveedor reutiliza el cálculo y cobra una fracción. Eso premia contextos que solo crecen por el final.
intro: Antes de generar, el modelo procesa todos los tokens de entrada. Si una llamada empieza igual que la anterior, ese cálculo se puede guardar y reutilizar. Los proveedores lo ofrecen como prompt caching, con tokens cacheados mucho más baratos y rápidos. En un agente, que manda casi el mismo contexto cien veces, es la diferencia entre un sistema viable y uno carísimo.
requires: [ventana-de-contexto, costo-y-latencia]
contrasts: []
see-also: [context-engineering]
---
### Cómo funciona

Lo que se guarda es el estado interno del modelo después de leer un prefijo, el llamado KV-cache. Sirve solo si los tokens son idénticos desde el principio: un solo token distinto invalida todo lo que viene después.

### Por qué cambia el diseño

Manus, que construyó uno de los primeros agentes generales, lo llamó la métrica más importante de un agente en producción. Las reglas que salen de ahí:

- **Prefijo estable.** Nada que cambie en cada llamada al principio. Un timestamp en la primera línea del system prompt rompe el caché en cada paso.
- **Solo agregar.** No editar mensajes viejos; sumar al final.
- **Serialización determinista.** Un JSON que cambia el orden de sus claves entre llamadas es un prefijo distinto.
- **No sacar herramientas a mitad de camino.** Cambiar la lista de herramientas cambia el principio de la ventana. Manus prefería deshabilitarlas sin quitarlas.

### La tensión con las otras técnicas

Compactar y podar reescriben el contexto, y eso invalida el caché. Se paga una vez. Lo razonable es compactar pocas veces y en bloque, no un poco en cada paso.

### Un número para orientarse

Con los precios de 2025 de Anthropic, un token leído del caché costaba la décima parte de uno normal. En un agente donde el noventa por ciento de cada llamada es prefijo repetido, el costo total baja varias veces.
