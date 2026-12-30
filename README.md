# `une-301549-document-audit`

> Parte del proyecto **A11ysaurio** — herramientas prácticas de accesibilidad digital.

Plugin de Antigravity y Agent Skill especializada en la **evaluación, auditoría y remediación de accesibilidad en documentos no web** (PDF, Word, LibreOffice, presentaciones) conforme a la norma **UNE-EN 301 549 (Capítulo 10)**, **WCAG 2.1 AA** y **PDF/UA (ISO 14289)**.

Pensada para consultores de accesibilidad, administraciones públicas, equipos de documentación y desarrolladores que necesitan cumplir con el **RD 1112/2018** y la **Ley Europea de Accesibilidad (EAA)** combinando rigor normativo con inspección técnica real.

## Qué incluye

```text
une-301549-document-audit/
├── plugin.json                                     # Manifiesto de plugin para Antigravity
└── skills/
    └── une-301549-document-audit/
        ├── SKILL.md                                # Flujo de auditoría y reglas de rigor
        ├── scripts/
        │   └── inspect_pdf.py                      # Inspector técnico rápido de metadatos y etiquetas PDF
        ├── references/
        │   ├── une-cap10-checklist.md              # Criterios UNE-EN 301 549 (Cap. 10) + mapeo WCAG/PDF-UA
        │   └── remediacion-pdf-ofimatica.md        # Guía técnica para Word, LibreOffice, PowerPoint y PDF
        └── resources/
            └── informe-auditoria-une.md            # Plantilla profesional de informe entregable
```

## Cómo instalarla

### Como Plugin de Antigravity (recomendado)
```bash
agy plugin install https://github.com/josehumanes/une-301549-document-audit
```

### Como Agent Skill (skills.sh / otros agentes compatibles)
```bash
npx skills add josehumanes/une-301549-document-audit
```

### Instalación manual en un proyecto (workspace)
Copia el repositorio en `.agents/plugins/une-301549-document-audit` en la raíz de tu proyecto.

## Integración recomendada (opcional)

Esta skill detecta y aprovecha automáticamente el servidor MCP **[Tagged PDF School](https://taggedpdfschool.pdfa.org/es)** (`tagged-pdf-school`, de la PDF Association) si lo tienes conectado en tu agente, para consultar al vuelo etiquetas, atributos y checkpoints oficiales de **PDF/UA / Matterhorn Protocol**. Si no lo tienes instalado, funciona igualmente con sus guías locales incluidas.

## Ejemplos de uso

- *"Audita este PDF según la UNE-EN 301 549 y dame un informe con las incidencias priorizadas."*
- *"Inspecciona el árbol de etiquetas y metadatos de este PDF para comprobar cumplimiento PDF/UA."*
- *"Tengo estos errores de PAC 2024 en un PDF: explícame qué criterio de la UNE incumplen y cómo corregirlos."*
- *"Revisa la estructura de este documento Word antes de exportarlo a PDF accesible."*
