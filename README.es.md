# Debate IA PT-BR

[Português](README.md) | [English](README.en.md) | **Español**

Plugin de Claude Code en el que Gemini (a través de Antigravity) hace una revisión adversaria del trabajo de Claude. Claude escribe y decide. Gemini solo critica.

El plugin está hecho para el portugués de Brasil: las skills, las instrucciones de revisión y los informes están en ese idioma, y las fuentes jurídicas son sitios oficiales brasileños. Esta página lo explica en español.

Son dos skills:

- **`debate-ia-pt-br`**: documentos, dictámenes y fundamentaciones. Gemini comprueba cada norma, precedente y dato leyendo la fuente oficial (Planalto, tribunales, Cámara, Senado, Ministerio Público). Claude solo acepta un "CONFIRMADA" cuando consta que la página se leyó de verdad.
- **`debate-codigo-pt-br`**: código y planificación. En la etapa 1, Gemini critica el plan antes de desarrollar, refactorizar, corregir o mejorar. En la etapa 2, revisa el código terminado antes de publicar. Claude comprueba cada crítica en el código, la acepta o la rechaza con pruebas y debate lo que quede.

En las dos skills el debate sigue hasta que no quedan pendientes de gravedad alta o media, hasta que deja de avanzar o hasta un máximo de 5 rondas. Si la divergencia continúa, prevalece Claude y el informe muestra las dos posiciones.

La nota sigue una escala fija de cinco criterios y no decide cuándo parar. Al final, una evaluación final sin memoria del debate puntúa la versión definitiva, y el informe la compara con la nota de la ronda 1.

## Requisitos

- Claude Code.
- [Antigravity CLI](https://antigravity.google/docs/cli) (`agy`) instalado, en el PATH y con la sesión iniciada. Para entrar, abra `agy` una vez en la terminal.
- Python 3.12 o posterior (solo la biblioteca estándar).

## Instalación

En Claude Code:

```
/plugin marketplace add alexccastilho/debate-ia-pt-br
/plugin install debate-ia-pt-br@alexccastilho-debate
```

Si también usa la skill `debate-ia-pt-br` en claude.ai, desactive la copia sincronizada en Claude Code para no tener dos versiones con el mismo nombre. Para usarla en claude.ai, descargue el ZIP de la [última versión](https://github.com/alexccastilho/debate-ia-pt-br/releases) y súbalo en el área de Skills de la configuración de claude.ai. En claude.ai no hay `agy`: la skill usa una herramienta MCP de Gemini o el navegador, y es Claude quien comprueba las fuentes.

Para actualizar después, ejecute esto en la terminal y reinicie Claude Code:

```
claude plugin marketplace update alexccastilho-debate
claude plugin update debate-ia-pt-br@alexccastilho-debate
```

## Cómo usar

Pídalo con sus palabras, dentro de Claude Code. Las skills están descritas en portugués, así que las expresiones en negrita son la forma más segura de activarlas:

- "Escreva o parecer sobre X **com debate**." (Escriba el dictamen sobre X con debate.)
- "**Tira a prova com o Gemini** neste texto." (Compruebe este texto con Gemini.)
- "**Debate o plano** com o Antigravity antes de começar." (Debata el plan con Antigravity antes de empezar.)
- "Antes de publicar, faz uma **revisão cruzada** do código com o Gemini." (Antes de publicar, haga una revisión cruzada del código con Gemini.)

El paso a paso, con ejemplos, lectura del informe y solución de problemas, está en la [guía de uso](docs/uso.es.md).

## Confidencialidad

Lo que se envía a Gemini sale de su ordenador y va a Google.

- **Documentos:** los nombres, CPF (número de identificación fiscal brasileño), números de proceso y datos de salud de terceros se sustituyen por etiquetas antes del envío y se restauran solo al final, en su ordenador.
- **Código:** Claude avisa una vez por repositorio y elige qué enviar (el plan, el diff y los archivos relacionados). Antes de enviar un archivo, comprueba el nombre con `scripts/sigilo.py` (`.env`, claves, certificados y credenciales nunca se envían). Las contraseñas y los tokens que aparezcan en el contenido se sustituyen por `<REMOVIDO>` (eliminado).
- **Gemini no lee su disco.** `agy` lee sin pedir permiso las carpetas marcadas como de confianza y no ofrece una regla para bloquear una carpeta concreta. Por eso `revisor.py` deniega toda lectura de archivos, y el revisor solo ve lo que está en el prompt. Lo único que puede ejecutar es el lector de fuentes oficiales. Detalles en [`docs/smoke-test.md`](docs/smoke-test.md) (en portugués).

## Limitaciones

- Planalto y otros organismos pueden cambiar el bloqueo del acceso automatizado en cualquier momento. Cuando una página rechaza el acceso, el punto queda como "NÃO LOCALIZADA" (no localizada) y pasa a la lista de no comprobados.
- La lista de dominios aceptados está en `scripts/fonte.py`. Los sitios donde cualquiera puede publicar (repositorios, páginas de paquetes, listas de correo) quedan fuera.
- La evaluación final cuesta una llamada más por debate. En el código, el peor caso es de 12 llamadas. Puede pedir un límite menor de rondas o prescindir de la evaluación final.
- El debate reduce errores, pero no sustituye la lectura del texto oficial de las normas centrales antes de presentar un escrito.

## Licencia

MIT. Vea [LICENSE](LICENSE).
