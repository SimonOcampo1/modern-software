---
title: Context rot
unit: context-engineering
summary: El rendimiento del modelo baja a medida que crece lo que tiene en la ventana, aunque la tarea siga siendo igual de fácil.
intro: Que un modelo acepte un millón de tokens no quiere decir que los use bien. Varios estudios muestran que la precisión cae a medida que crece la entrada, incluso en tareas triviales como encontrar una frase o repetir un texto. A esa degradación se le dice context rot. Es la razón por la que el context engineering existe.
requires: [ventana-de-contexto]
contrasts: []
see-also: [lost-in-the-middle]
---
### Qué se observó

Chroma probó 18 modelos en 2025 con tareas que no se vuelven más difíciles al alargarse: encontrar una frase en un texto, responder sobre un dato que está ahí, repetir una lista. En todos los casos la precisión bajó a medida que crecía la entrada. Los distractores, frases parecidas a la respuesta pero que no lo son, empeoraron todo más rápido.

### Por qué los benchmarks no lo mostraban

La prueba clásica, la aguja en un pajar, esconde una frase literal en un texto largo y pide encontrarla. Los modelos la pasan casi perfecto porque basta con una coincidencia de palabras. Cuando la respuesta pide entender en lugar de encontrar, o hay distractores, la curva se cae.

### Por qué pasa

No hay una explicación cerrada. La hipótesis más citada está en la arquitectura: la atención reparte su peso entre todos los tokens, y con más tokens cada uno recibe menos. Los modelos además se entrenan con más ejemplos cortos que largos.

### Qué implica

- La ventana máxima es un techo técnico, no una recomendación.
- Llenar la ventana tiene costo en calidad, no solo en plata.
- Conviene medir el sistema con contextos del tamaño real que va a tener en producción, no con la demo de diez líneas.

### Un ejemplo

Un chatbot de soporte funciona bien los primeros veinte mensajes. En el mensaje ochenta empieza a olvidarse de una condición que el usuario dijo al principio. El modelo no cambió: la ventana se llenó.
