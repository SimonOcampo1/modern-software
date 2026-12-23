---
title: Lost in the middle
unit: context-engineering
summary: Los modelos usan mejor lo que está al principio y al final de la ventana que lo que queda en el medio.
intro: Un estudio de Stanford de 2023 puso la respuesta correcta en distintas posiciones de un contexto largo y midió cuánto acertaba el modelo. La curva salió en forma de U: alta cuando el dato estaba al principio o al final, baja cuando estaba en el medio. El hallazgo dio nombre a un problema que sigue presente, más atenuado, en los modelos actuales.
requires: [ventana-de-contexto]
contrasts: []
see-also: [context-rot]
---
### El experimento

Liu y otros (2023) le dieron al modelo veinte documentos y una pregunta cuya respuesta estaba en uno solo. Movieron ese documento de la primera a la última posición. Con el documento en el medio, algunos modelos acertaban menos que sin ningún documento.

### Por qué importa la posición

Los modelos aprenden durante el entrenamiento que lo importante suele estar al principio (la consigna) y al final (la pregunta). Lo del medio recibe menos atención.

### Qué hacer con esto

- **Instrucciones clave al principio y recordadas al final.** En tareas largas, repetir la consigna cerca de la pregunta ayuda.
- **Lo más relevante en los extremos.** Si se traen documentos, ordenarlos para que los mejores no queden en el medio.
- **Menos documentos.** Si hay veinte y sirven tres, mandar tres resuelve el problema de raíz.
- **El plan al final.** Los agentes que reescriben su lista de tareas al final del contexto en cada paso la mantienen en la zona que más se atiende.

### Su relación con context rot

Lost in the middle trata sobre dónde está el dato. Context rot trata sobre cuántos tokens hay. Son dos efectos distintos y se suman: un dato en el medio de una ventana enorme es el peor caso.
