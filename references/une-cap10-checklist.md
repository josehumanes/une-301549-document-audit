# Checklist de Evaluación: UNE-EN 301 549 (Capítulo 10 — Documentos no web)

Referencia práctica basada en la **UNE-EN 301 549 (v3.2.1)** para documentos electrónicos no web (PDF, Word, LibreOffice, presentaciones, etc.) y su alineación con **WCAG 2.1 Nivel AA** y **PDF/UA (ISO 14289-1)**.

> **Nota sobre criterios no aplicables:** Algunos criterios heredados de WCAG (como atajos de teclado o pausar animaciones) solo aplican si el documento contiene elementos interactivos, scripts o multimedia. Márcalos como `No aplica` cuando corresponda.

---

## 10.1 Perceptible

| Criterio UNE | Nombre | Qué verificar en el documento | Relación PDF/UA / Técnica |
| :--- | :--- | :--- | :--- |
| **10.1.1.1** | Contenido no textual | Todas las imágenes informativas, gráficos e iconos tienen texto alternativo equivalente (`/Alt`). Las imágenes decorativas están marcadas como **artefactos**. | Etiqueta `Figure` con atributo `Alt`; elementos decorativos fuera del árbol como `Artifact`. |
| **10.1.2.1 – 10.1.2.5** | Medios tempodependientes | Solo si el documento incrusta audio o vídeo: transcripción, subtítulos y/o audiodescripción. | `No aplica` en documentos estáticos sin multimedia. |
| **10.1.3.1** | Información y relaciones | La estructura visual está reflejada semánticamente: encabezados jerárquicos (`H1`–`H6`), párrafos (`P`), listas reales (`L`/`LI`), tablas de datos con encabezados (`TH` + `Scope`), citas y notas al pie. | Árbol de etiquetas válido; sin tablas usadas solo para maquetación; sin texto en negrita simulando encabezados. |
| **10.1.3.2** | Secuencia significativa | El orden de lectura programático (árbol de etiquetas) coincide con el orden lógico de lectura visual, especialmente en columnas, cuadros de texto y portadas. | Orden del árbol de etiquetas coherente con el flujo de lectura. |
| **10.1.3.3** | Características sensoriales | Las instrucciones no dependen únicamente de forma, tamaño, posición visual o sonido (ej. "ver recuadro azul a la derecha"). | Referenciar por título, número de sección o nombre de tabla/figura. |
| **10.1.3.4** | Orientación | El documento no bloquea innecesariamente la visualización en una orientación si el visor permite adaptarlo. | Generalmente `Cumple` salvo restricciones forzadas. |
| **10.1.3.5** | Identificar el propósito de la entrada | En formularios que recogen datos del usuario (nombre, email, teléfono), los campos están claramente identificados. | Campos de formulario etiquetados y con tooltip (`TU`) descriptivo. |
| **10.1.4.1** | Uso del color | El color no es el único medio para transmitir información (ej. estados en verde/rojo, enlaces solo diferenciados por color sin subrayado ni indicador). | Añadir texto, iconos con `Alt`, patrones en gráficos o subrayado en enlaces. |
| **10.1.4.3** | Contraste (mínimo) | Relación de contraste mínima **4.5:1** para texto normal y **3:1** para texto grande (≥18 pt o ≥14 pt negrita). | Verificación visual / herramienta de contraste (CCA). |
| **10.1.4.4** | Cambio de tamaño del texto | El texto puede ampliarse hasta un 200% sin pérdida de contenido o funcionalidad (en PDF, texto real vectorial y no rasterizado). | Evitar texto incrustado en imágenes de baja resolución. |
| **10.1.4.5** | Imágenes de texto | No se usan imágenes de texto cuando puede usarse texto real (salvo logotipos o casos esenciales). | Reemplazar capturas de tablas/textos por texto nativo. |
| **10.1.4.10** | Reajuste (Reflow) | Cuando el formato o visor lo soporta, el contenido etiquetado permite reajuste sin pérdida de información. | Etiquetado correcto sin saltos de línea manuales forzados. |
| **10.1.4.11** | Contraste no textual | Contraste mínimo **3:1** para componentes de interfaz (bordes de campos de formulario) y objetos gráficos informativos (barras/líneas de gráficos). | Verificación visual en gráficos y formularios. |
| **10.1.4.12** | Espaciado de texto | El texto no se corta ni solapa si el usuario ajusta espaciado en herramientas compatibles. | Evitar cajas de texto con altura fija demasiado justa en origen. |

---

## 10.2 Operable

| Criterio UNE | Nombre | Qué verificar en el documento | Relación PDF/UA / Técnica |
| :--- | :--- | :--- | :--- |
| **10.2.1.1** | Teclado | Todos los elementos interactivos (enlaces, marcadores, campos de formulario, botones) son operables solo con teclado. | Anotaciones correctamente vinculadas en el árbol (`Link-OBJR`, `Form`). |
| **10.2.1.2** | Sin trampas para el foco del teclado | El foco del teclado no queda atrapado en ningún elemento interactivo o formulario. | Prueba manual con `Tab` / `Shift+Tab`. |
| **10.2.4.2** | Titulado de documentos | El documento tiene un **título descriptivo** en sus metadatos y está configurado para mostrarse en la barra de título del visor. | Metadato `dc:title` / `Title` + `DisplayDocTitle = true`. |
| **10.2.4.3** | Orden del foco | El orden de tabulación en enlaces y campos de formulario sigue una secuencia lógica. | Propiedad de página `Tabs = /S` (usar estructura del documento). |
| **10.2.4.4** | Propósito de los enlaces (en contexto) | El texto de cada enlace describe su destino o propósito (evitar "haz clic aquí", "más info" o URLs crudas largas sin contexto). | Texto descriptivo en el enlace + `Contents` si aplica. |
| **10.2.4.6** | Encabezados y etiquetas | Los encabezados y las etiquetas de campos de formulario describen claramente el tema o propósito de la sección/campo. | Revisión editorial y semántica de `H1`–`H6` y tooltips de formulario. |
| **10.2.4.7** | Foco visible | Al navegar por teclado por enlaces o campos de formulario, el indicador de foco es visible. | Verificar en visor PDF estándar. |

---

## 10.3 Comprensible

| Criterio UNE | Nombre | Qué verificar en el documento | Relación PDF/UA / Técnica |
| :--- | :--- | :--- | :--- |
| **10.3.1.1** | Idioma del documento | El idioma principal del documento está declarado programáticamente (ej. `es-ES`). | Atributo `/Lang` en el catálogo del PDF o idioma del documento en Word. |
| **10.3.1.2** | Idioma de las partes | Los fragmentos en otro idioma (citas, párrafos en inglés, etc.) tienen su atributo de idioma específico. | Atributo `/Lang` en la etiqueta `Span` o `P` correspondiente. |
| **10.3.2.1 – 10.3.2.2** | Predecible (foco y entradas) | En formularios interactivos, recibir el foco o cambiar un valor no provoca cambios de contexto inesperados. | `No aplica` en documentos estáticos. |
| **10.3.3.1 – 10.3.3.4** | Asistencia en la entrada de datos | En formularios: errores identificados en texto, etiquetas/instrucciones claras (incluidos campos obligatorios y formatos esperados), sugerencias y prevención de errores. | Etiquetas visibles + `TU` (tooltip) + indicadores de obligatoriedad accesibles. |

---

## 10.4 Robusto

| Criterio UNE | Nombre | Qué verificar en el documento | Relación PDF/UA / Técnica |
| :--- | :--- | :--- | :--- |
| **10.4.1.1** | Procesamiento (validez estructural) | El documento cumple la especificación estructural de su formato sin etiquetas corruptas, nodos huérfanos ni conflictos de anidación. | Validación automática sin errores críticos en **PAC 2024** y **veraPDF** (perfil PDF/UA-1). |
| **10.4.1.2** | Nombre, función y valor | Todos los controles interactivos (campos de texto, casillas, botones, enlaces) exponen su nombre accesible, rol y estado a los productos de apoyo. | Etiquetas `Form` con `OBJR`, tooltip (`TU`) y roles estándar PDF/UA. |

---

## 10.5 y 10.6 (Subtítulos y audiodescripción)
- **10.5 Posicionamiento de subtítulos** y **10.6 Posicionamiento de audiodescripción:** Aplican únicamente si el documento contiene vídeo sincronizado con subtítulos o audiodescripción. En documentos convencionales se marcan como `No aplica`.

---

## Criterios de verificación rápida para el agente
Cuando audites un documento, recuerda indicar siempre qué parte se ha podido comprobar directamente y qué parte requiere:
- **Validación automática PDF/UA:** PAC 2024 (PDF Accessibility Checker) o veraPDF.
- **Revisión visual:** Contraste de color (Colour Contrast Analyser), imágenes de texto, gráficos.
- **Prueba con producto de apoyo:** Lectura secuencial y navegación por encabezados/tablas con NVDA o VoiceOver.
