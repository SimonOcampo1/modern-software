---
title: Recuperación just-in-time
unit: context-engineering
summary: En vez de cargar todo al principio, el agente guarda referencias livianas y trae el contenido con herramientas cuando lo necesita.
intro: La alternativa a meter todo en el prompt es darle al agente formas de ir a buscar. Guarda nombres de archivos, rutas o consultas, y trae el contenido en el momento en que lo necesita. Es como trabaja una persona con una computadora: no memoriza el disco, sabe dónde buscar.
requires: [context-engineering, busqueda-agentica]
contrasts: [rag]
see-also: [skills]
---
### Cómo funciona

El agente arranca con poco: la tarea, instrucciones y herramientas como listar, buscar y leer. Explora. Cada resultado le da pistas para la búsqueda siguiente: el nombre de un archivo, su carpeta, su tamaño, la fecha. Esos metadatos ya orientan sin cargar el contenido.

### Frente a RAG

RAG clásico busca una vez, antes de generar, y mete los fragmentos que encontró. Just-in-time deja que el agente busque cuantas veces quiera y decida qué leer entero. RAG es más rápido y predecible; just-in-time encuentra cosas que una sola búsqueda no encuentra y no llena la ventana con fragmentos que no servían.

### Revelación progresiva

La misma idea aplicada en capas. El agente ve primero un índice (nombres y una línea de descripción), después abre lo que parece relevante, y recién entonces lee el detalle. Las skills de los agentes de código funcionan así: el agente ve el nombre y la descripción de cada una y carga la instrucción completa solo cuando la tarea la pide.

### El costo

- Cada búsqueda es un paso más, con su latencia.
- El agente puede no buscar algo que necesitaba, o buscar mal.
- Necesita buenas herramientas. Un grep y un lector de archivos bien descritos rinden más que un buscador semántico opaco.

### Lo híbrido

En la práctica se combina: lo que se usa siempre se precarga (las instrucciones del repo), y lo demás se busca. Claude Code hace exactamente eso con `CLAUDE.md` más grep y lectura de archivos.
