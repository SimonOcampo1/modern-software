---
title: Fallas de contexto
unit: context-engineering
summary: Cuatro formas en que una ventana larga rompe a un agente: envenenamiento, distracción, confusión y choque.
intro: Drew Breunig ordenó en 2025 las maneras en que un contexto largo hace fallar a un agente. Ponerles nombre sirve para diagnosticar: cada una tiene su síntoma y su arreglo. Son envenenamiento, distracción, confusión y choque.
requires: [context-rot]
contrasts: []
see-also: [compactacion]
---
### Envenenamiento

Un error entra en el contexto, por una alucinación o un resultado de herramienta mal leído, y el agente lo toma como cierto en todos los pasos siguientes. El error se refuerza cada vez que se vuelve a leer. **Arreglo:** validar lo que entra y, cuando se detecta, cortar y empezar con un contexto limpio en lugar de discutir con el agente.

### Distracción

El historial crece tanto que el modelo se apoya en lo que ya hizo en vez de pensar el problema. Repite acciones viejas. **Arreglo:** compactar el historial.

### Confusión

Información o herramientas que sobran. Un modelo con cuarenta herramientas elige peor que con diez, aunque las treinta de más no tengan nada que ver con la tarea. **Arreglo:** curar las herramientas y los documentos; cargar solo lo que la tarea pide.

### Choque

Partes del contexto se contradicen: una instrucción vieja contra una nueva, dos documentos con datos distintos, un primer intento equivocado que sigue ahí. **Arreglo:** podar lo que quedó viejo y dejar una sola versión de cada cosa.

### Cómo usarlo

Cuando un agente empieza a fallar a mitad de una tarea, la pregunta útil es cuál de las cuatro está pasando. Cada una pide un arreglo distinto, y aplicar el equivocado no ayuda: compactar no resuelve un envenenamiento si el resumen arrastra el error.
