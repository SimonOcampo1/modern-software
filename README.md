# Software moderno

Una wiki con diccionario y mapa de conceptos sobre las ideas que ordenan el desarrollo de software con IA: context engineering, agentes, orquestación, evals, RAG, desarrollo con agentes, LLMOps y seguridad. La idea es entender la arquitectura de cada tema, no aprender una librería.

**[Ver el sitio](https://modern-software-ebon.vercel.app)**

## Cómo está hecho

- **Doce unidades y un mapa de 59 conceptos.** Cada concepto es un Markdown (`concepts/`) con relaciones tipadas: `requires`, `contrasts` y `see-also`. El mapa 3D se puede filtrar por unidad y por tipo de relación.
- **Lo estable separado de lo que vence.** Cada unidad (`units/`) tiene tres secciones: *Núcleo* (el problema, la arquitectura, los trade-offs), *Herramientas* (lo que lo implementa hoy, con fecha) y *Proyecto* (algo para construir y medir).
- **Hecho para estudiarse con un tutor.** Cada unidad escrita se puede bajar en un solo Markdown para importarla en [LearnHarness](https://github.com/amosblomqvist/learnharness).
- **Fuentes verificadas** en `sources.json`, enlazadas desde cada concepto.

Hoy está escrita la unidad 5, *Context engineering*. Las otras once ya tienen sus conceptos en el mapa, con resumen y relaciones.

## Uso

```bash
python3 build.py        # units/ + concepts/ + sources.json -> site/
python3 test_build.py   # parser, relaciones, grafo y export
python3 -m http.server -d site
```

Para escribir una unidad: completá el cuerpo de `units/<unidad>.md` con `## Núcleo`, `## Herramientas` y `## Proyecto`, ponele `tools-as-of:`, y sumale `intro:` y cuerpo a cada concepto de la unidad.

El motor salió de [niche-mastery](https://github.com/SimonOcampo1/niche-mastery) (`build.py`, solo stdlib) y usa su sistema visual (`DESIGN.md`, `web/tokens.css`).
