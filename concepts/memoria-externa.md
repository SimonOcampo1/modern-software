---
title: Memoria externa
unit: context-engineering
summary: El agente escribe notas fuera de la ventana y las vuelve a leer cuando le sirven. Así la memoria sobrevive a la compactación y a otras sesiones.
intro: La ventana se vacía al terminar la sesión y se comprime en las tareas largas. Para recordar, el agente escribe afuera: un archivo de notas, una lista de tareas, una base de datos. Después lo vuelve a leer cuando hace falta. Es la estrategia de escribir afuera, y la que permite trabajar durante horas o retomar mañana.
requires: [context-engineering]
contrasts: []
see-also: [compactacion]
---
### Formas que toma

- **Lista de tareas.** El agente mantiene un `todo.md` y lo reescribe en cada paso. Además de recordar, vuelve a poner el plan al final del contexto, que es donde más se atiende.
- **Notas de trabajo.** Lo descubierto, lo intentado, lo que falló. Sobrevive a una compactación sin depender del resumen.
- **Memoria entre sesiones.** Preferencias del usuario, decisiones de un proyecto, hechos aprendidos. Se guarda en archivos o en una base y se carga al empezar la sesión siguiente.

### Escribir es fácil, recuperar es lo difícil

Una memoria que crece sin control vuelve a llenar la ventana. Hace falta decidir qué se carga siempre (un índice corto) y qué se busca a demanda (el detalle). Es la misma revelación progresiva de la recuperación just-in-time.

### Riesgos

- **Memoria vieja.** Un hecho que era cierto hace un mes puede no serlo hoy. Conviene fechar las notas y verificar antes de actuar sobre ellas.
- **Memoria envenenada.** Un error guardado como hecho se repite en todas las sesiones futuras.

### Un ejemplo

Un agente de código anota en un archivo del proyecto que los tests tienen que correr desde cierta carpeta y por qué. En la sesión siguiente lo lee al entrar y no repite el error que le costó media hora la vez anterior.
