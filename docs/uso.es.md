# Guía de uso

[Português](uso.md) | [English](usage.en.md) | **Español**

Para instalar, vea el [README](../README.es.md). Las skills funcionan en portugués de Brasil, igual que los mensajes y los informes. Esta guía muestra el texto original con su traducción.

## 1. Antes del primer debate

Compruebe en la terminal:

```
python --version
agy models
```

Python debe ser 3.12 o posterior. El segundo comando debe listar los modelos. Si pide iniciar sesión, abra `agy` una vez y entre en su cuenta.

## 2. Qué skill usar

| Usted quiere | Skill | Ejemplo de petición |
|---|---|---|
| Redactar o comprobar un dictamen, escrito o documento con normas | `debate-ia-pt-br` | "Escreva o parecer sobre X com debate." |
| Someter un plan a crítica antes de programar | `debate-codigo-pt-br`, etapa 1 | "Debate o plano com o Antigravity antes de começar." |
| Revisar código terminado antes de publicar | `debate-codigo-pt-br`, etapa 2 | "Faz uma revisão cruzada do código com o Gemini." |

Claude elige la skill según la petición. Para llamarla directamente, escriba `/debate-ia-pt-br:debate-ia-pt-br` o `/debate-ia-pt-br:debate-codigo-pt-br`. Para textos cortos y publicaciones en redes, el debate no compensa.

## 3. Debate de un documento

1. Indique el objetivo, a quién defiende el escrito y los hechos. Ejemplo: "Escreva com debate um parecer sobre o prazo de guarda de prontuário. Os fatos são estes: ..." (Escriba con debate un dictamen sobre el plazo de conservación de historias clínicas. Los hechos son estos: ...).
2. Claude investiga, redacta y sustituye los datos de terceros por etiquetas.
3. Gemini critica el texto y comprueba las citas en la fuente oficial.
4. Claude comprueba cada crítica, corrige o rechaza con la fuente, y el debate sigue hasta la parada.
5. Usted recibe el documento limpio, con los nombres reales restaurados, y un resumen en el chat.

Lea siempre la lista de **não conferidos** (no comprobados): es lo que quedó fuera del texto por falta de fuente.

## 4. Debate de código

1. **Plan:** con el plan listo y nada implementado, pida el debate del plan. La primera vez en cada repositorio, Claude avisa de que se enviarán fragmentos a Google y espera su sí.
2. **Implementación:** siga con el plan revisado.
3. **Código:** antes del commit final, push o release, pida la revisión cruzada. Claude ejecuta las pruebas, envía el diff y los archivos relacionados, y reproduce cada hallazgo antes de aceptarlo.

Las dos etapas son independientes: puede pedir solo una. El debate es un paso adicional y no sustituye las pruebas ni su propia revisión.

## 5. Ajustes que puede pedir

- "Com debate, no máximo 2 rodadas." (Con debate, 2 rondas como máximo.)
- "Com debate, sem a avaliação final." (Con debate, sin la evaluación final.)
- "Não envie o arquivo X." (No envíe el archivo X.)

## 6. Cómo leer el informe

- **Aceitos e rejeitados (aceptados y rechazados):** en el debate de código, qué cambió y qué se rechazó, con el motivo.
- **Divergências finais (divergencias finales):** las dos posiciones. Vale la decisión de Claude, y usted puede cambiarla.
- **Motivo da parada (motivo de la parada):** sin pendientes, sin progreso o límite de 5 rondas.
- **Notas:** cinco criterios de 0 a 2. Con un punto de gravedad alta abierto, la nota no pasa de 6. Compare la nota inicial con la de la evaluación final.
- **Fontes lidas (fuentes leídas):** cuántas páginas oficiales abrió de verdad el revisor.

## 7. Problemas comunes

| Mensaje o señal | Qué hacer |
|---|---|
| "[WinError 2]" o "No such file or directory: 'agy'" | `agy` no está instalado o no está en el PATH. Instale Antigravity CLI y abra una terminal nueva. |
| "Abra o agy uma vez no terminal e entre na conta." (Abra agy una vez y entre en la cuenta.) | Abra `agy`, inicie sesión y vuelva a pedirlo. |
| "Cota do modelo esgotada." (Cuota del modelo agotada.) | Espere a que se renueve la cuota. El plugin no cambia de modelo por su cuenta. |
| "O comando python não está no PATH" (python no está en el PATH) | Reinstale Python 3.12+ con la opción de PATH marcada. |
| "rodada perdida" (ronda perdida) | El revisor intentó un comando prohibido. El script ya lo reintentó una vez, y Claude sigue con lo que tiene. |
| "Tempo esgotado esperando o revisor (11 min)." (Tiempo agotado esperando al revisor.) | Vuelva a pedirlo con menos archivos o con un texto más corto. |
| "Comando fora da regra foi executado" (Se ejecutó un comando fuera de las reglas) | Claude descarta la ronda y le avisa. No la repita sin entender el motivo. |
| Cita "NÃO LOCALIZADA" (no localizada) | La página rechazó el acceso o no contiene el fragmento. Abra el sitio oficial y compruébelo usted mismo. |

## 8. Uso de los scripts en la terminal

En la carpeta del repositorio, los scripts también funcionan por separado:

```
# Leer una fuente oficial y encontrar un fragmento
python -I scripts/fonte.py https://www.planalto.gov.br/ccivil_03/leis/l8078.htm direitos básicos do consumidor

# Lo mismo para documentación técnica
python -I scripts/fonte.py https://docs.python.org/3/library/json.html json.dumps --lista tecnica

# Comprobar si un archivo tiene un nombre sensible (código de salida 1 = no lo envíe)
python -I scripts/sigilo.py --checar .env src/app.py

# Enviar un prompt al revisor (el contenido va a Google)
python -I scripts/revisor.py --modo codigo --prompt prompt.txt
```

`sigilo.py` solo comprueba el nombre del archivo. Antes de ejecutar `revisor.py` por su cuenta, revise el contenido y quite contraseñas y datos personales.
