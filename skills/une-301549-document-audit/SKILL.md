---
name: une-301549-document-audit
description: >-
  Evalúa, audita y remedia la accesibilidad de documentos no web (PDF, Word,
  presentaciones y documentos ofimáticos) conforme a la norma UNE-EN 301 549
  (Capítulo 10), WCAG 2.1 AA y PDF/UA (ISO 14289). Úsala cuando el usuario pida
  revisar la accesibilidad de un documento, comprobar cumplimiento UNE-EN 301 549
  o RD 1112/2018, interpretar errores de PAC/veraPDF/Acrobat, inspeccionar un
  árbol de etiquetas PDF o generar un informe de auditoría y plan de remediación.
---

# Auditoría y Remediación de Accesibilidad Documental (UNE-EN 301 549)

Esta skill guía al agente para realizar evaluaciones rigurosas de accesibilidad en documentos no web (PDF, DOCX, ODT, PPTX) siguiendo el **Capítulo 10 de la norma UNE-EN 301 549**, su correspondencia con **WCAG 2.1 AA** y los requisitos técnicos de **PDF/UA (ISO 14289)**, combinando rigor normativo con remediación técnica práctica.

## Principios de rigor obligatorios

1. **No inventar verificaciones:** Si no tienes acceso visual al documento, a su árbol de etiquetas real o a sus estilos/colores (por ejemplo, si solo dispones de texto plano extraído), **nunca** marques un criterio visual o estructural como "Cumple". Márcalo como `Pendiente de verificación manual` e indica exactamente qué comprobar y con qué herramienta (PAC 2024, veraPDF, Adobe Acrobat Pro, lector de pantalla).
2. **Separar norma y remediación:** Cada incidencia debe indicar:
   - El **criterio exacto de la UNE-EN 301 549** (ej. `10.1.3.1 Información y relaciones`).
   - El **impacto real** en usuarios de productos de apoyo (lectores de pantalla, navegación por teclado, baja visión).
   - La **solución técnica concreta** (en el PDF etiquetado y/o en el documento origen).
3. **Priorizar la corrección en origen:** Siempre que el usuario tenga el archivo editable (Word, LibreOffice, InDesign, PowerPoint), prioriza corregir en origen y reexportar correctamente a PDF etiquetado antes que remediar manualmente el PDF final.

---

## Flujo de trabajo paso a paso

### Paso 1: Definir el alcance y contexto
Identifica o pregunta brevemente si no está claro:
- **Tipo de documento y formato:** PDF, Word (`.docx`), LibreOffice (`.odt`), presentación (`.pptx`), formulario interactivo, etc.
- **Material disponible:** archivo original, texto extraído, árbol de etiquetas, capturas o informe previo de PAC 2024 / veraPDF / Acrobat.
- **Objetivo de la evaluación:** cumplimiento legal (RD 1112/2018, Ley Europea de Accesibilidad / EAA, licitación pública) o mejora interna.

### Paso 2: Inspección inicial (Triaje rápido)
Si dispones de un archivo `.pdf` local, ejecuta primero el script de inspección técnica [inspect_pdf.py](./scripts/inspect_pdf.py) para obtener evidencias reales de metadatos y estructura:

```bash
uv run --with pypdf python scripts/inspect_pdf.py "<ruta_al_archivo.pdf>"
```
*(Si `uv` no está disponible, ejecuta `python scripts/inspect_pdf.py "<ruta_al_archivo.pdf>"`; añade `--json` si necesitas salida estructurada.)*

Antes de bajar al detalle criterio por criterio, comprueba los **bloqueantes críticos**:
- ¿El documento es una imagen escaneada sin OCR o tiene texto real seleccionable?
- ¿El PDF está etiquetado (`/StructTreeRoot` presente) o carece de árbol de etiquetas?
- ¿Tiene definidos metadatos básicos: **título del documento** (`Title` + `DisplayDocTitle`) e **idioma principal** (`Lang`)?
- ¿Contiene elementos complejos: tablas de datos, gráficos, fórmulas, formularios interactivos o multimedia?

Si el PDF es un escaneo sin texto ni etiquetas, indícalo de inmediato como **fallo crítico estructural** antes de detallar criterios menores.

### Paso 3: Evaluación normativa (UNE-EN 301 549 — Capítulo 10)
Consulta [une-cap10-checklist.md](./references/une-cap10-checklist.md) y evalúa el documento por bloques:
1. **Perceptible (`10.1`):** texto alternativo, estructura y relaciones, secuencia de lectura, uso del color, contraste, imágenes de texto.
2. **Operable (`10.2`):** teclado (si es interactivo), título del documento, orden del foco, propósito de enlaces, encabezados y etiquetas.
3. **Comprensible (`10.3`):** idioma principal y cambios de idioma, consistencia y validación en formularios.
4. **Robusto (`10.4`):** validez estructural de etiquetas (PDF/UA) y nombre/función/valor en controles interactivos.

Clasifica cada criterio en uno de estos estados:
- `Cumple`
- `No cumple` (indicar severidad: **Crítica**, **Alta**, **Media**, **Baja**)
- `No aplica`
- `Pendiente de verificación manual`

### Paso 4: Plan de remediación técnica
Consulta [remediacion-pdf-ofimatica.md](./references/remediacion-pdf-ofimatica.md) para proponer soluciones accionables adaptadas al formato del usuario:
- **Si hay archivo origen (Word / LibreOffice / PowerPoint):** pasos concretos de estilos, tablas, textos alternativos y exportación correcta a PDF etiquetado.
- **Si solo existe el PDF:** correcciones concretas en el árbol de etiquetas (`H1`–`H6`, `Table`/`TH`/`Scope`, `L`/`LI`, `Figure` + `/Alt`, `Link` + `Link-OBJR`, artefactos, orden de lectura, metadatos).
- **Integración opcional con MCP `tagged-pdf-school` (PDF Association):** Si el servidor MCP `tagged-pdf-school` está disponible en el entorno, consúltalo (`get_tag`, `get_attribute`, `get_property`, `get_checkpoint`, `search_tags`, `search_attributes`) antes de recomendar remediaciones técnicas complejas en PDF etiquetado, para verificar las reglas oficiales de **PDF/UA** y citar el checkpoint exacto de **Matterhorn Protocol** junto al criterio UNE-EN 301 549. Si no está disponible, apóyate en `references/remediacion-pdf-ofimatica.md`.

### Paso 5: Generar el informe entregable
Cuando el usuario solicite un informe formal o cierre de auditoría, utiliza la estructura de [informe-auditoria-une.md](./resources/informe-auditoria-une.md) para entregar:
- Resumen ejecutivo y estado global de conformidad.
- Tabla de incidencias mapeadas a criterios UNE-EN 301 549.
- Hoja de ruta de remediación priorizada (qué corregir primero para mayor impacto).
- Lista de comprobaciones manuales recomendadas (PAC 2024, veraPDF, prueba con NVDA/VoiceOver).
