# `une-301549-document-audit`

Skill para agentes de IA especializada en la **evaluación, auditoría y remediación de accesibilidad en documentos no web** (PDF, Word, LibreOffice, presentaciones) conforme a la norma **UNE-EN 301 549 (Capítulo 10)**, **WCAG 2.1 AA** y **PDF/UA (ISO 14289)**.

Pensada para consultores de accesibilidad, administraciones públicas, equipos de documentación y desarrolladores que necesitan cumplir con el **RD 1112/2018** y la **Ley Europea de Accesibilidad (EAA)** sin quedarse solo en teoría normativa.

## Qué incluye

```text
une-301549-document-audit/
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

### Instalación rápida (skills.sh / CLI)
```bash
npx skills add josehumanes/une-301549-document-audit
```

### En Antigravity (global)
Copia la carpeta `une-301549-document-audit` dentro de:
- Windows: `%USERPROFILE%\.gemini\config\skills\une-301549-document-audit`
- macOS / Linux: `~/.gemini/config/skills/une-301549-document-audit`

### En un proyecto concreto (workspace)
Copia la carpeta dentro de `.agents/skills/une-301549-document-audit` en la raíz de tu repositorio.

### Otros agentes compatibles con Agent Skills (`SKILL.md`)
Copia la carpeta en el directorio de skills de tu agente (por ejemplo `.claude/skills/` o equivalente).

## Ejemplos de uso

- *"Audita este PDF según la UNE-EN 301 549 y dame un informe con las incidencias priorizadas."*
- *"Tengo estos errores de PAC 2024 en un PDF: explícame qué criterio de la UNE incumplen y cómo corregirlos."*
- *"Revisa la estructura de este documento Word antes de exportarlo a PDF accesible."*
