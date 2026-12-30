# Guía Técnica de Remediación: PDF Etiquetado (PDF/UA) y Documentos Ofimáticos

Usa esta guía para convertir cada fallo detectado bajo la **UNE-EN 301 549 (Capítulo 10)** en pasos concretos y ejecutables de corrección.

---

## 1. Remediación en origen (Word / LibreOffice / PowerPoint)

**Regla de oro:** Siempre que exista el archivo editable, corrige en origen y exporta de nuevo. Remediar un PDF roto a mano es más lento y frágil.

### Microsoft Word / LibreOffice Writer
1. **Encabezados (`10.1.3.1`, `10.2.4.6`):**
   - Usa siempre los estilos nativos (`Título 1`, `Título 2`, `Título 3`...).
   - Nunca simules un encabezado cambiando solo el tamaño o la negrita.
   - Mantén un único `Título 1` principal y evita saltar niveles (ej. de `H1` a `H3`).
2. **Listas (`10.1.3.1`):**
   - Usa las herramientas nativas de viñetas o numeración. Nunca escribas guiones o números manualmente al inicio de cada línea.
3. **Tablas (`10.1.3.1`):**
   - Úsalas solo para datos tabulares, nunca para maquetar columnas.
   - Marca la primera fila como **Repetir fila de título** (`Propiedades de tabla > Fila`).
   - Evita celdas combinadas o divididas complejas siempre que sea posible.
   - Desactiva "Permitir dividir las filas entre páginas" si dificulta la lectura.
4. **Imágenes y gráficos (`10.1.1.1`):**
   - Añade **Texto alternativo** conciso y equivalente al propósito de la imagen.
   - Marca las imágenes puramente decorativas como **Decorativa** (Word) para que se exporten como artefactos.
   - En gráficos complejos, resume la tendencia o dato clave en el `Alt` y ofrece los datos en texto o tabla cercana.
5. **Idioma y metadatos (`10.2.4.2`, `10.3.1.1`, `10.3.1.2`):**
   - Define el **Título** en `Archivo > Información > Propiedades`.
   - Configura el idioma principal del documento y marca el idioma específico en citas o términos largos en otro idioma.
6. **Enlaces (`10.2.4.4`):**
   - Usa texto descriptivo (ej. *"Descargar guía de accesibilidad (PDF)"* en lugar de *"aquí"* o una URL larga).
7. **Exportación correcta a PDF etiquetado:**
   - **Nunca uses "Imprimir a PDF"** (destruye por completo el árbol de etiquetas).
   - En Word: `Archivo > Guardar como > PDF > Opciones` y marca:
     - *Crear marcadores usando: Encabezados*
     - *Propiedades del documento*
     - *Etiquetas de estructura del documento para accesibilidad*
   - En LibreOffice: `Archivo > Exportar como > Exportar como PDF` y activa **PDF universalmente accesible (PDF/UA)**.

### Presentaciones (PowerPoint / Impress)
- Usa siempre **diseños de diapositiva nativos** (Título, Título y objetos) en lugar de cuadros de texto sueltos.
- Verifica el **orden de lectura** en el Panel de selección (en PowerPoint se lee de abajo arriba en la lista del panel).
- Asigna un título único a cada diapositiva (puede estar oculto visualmente si el diseño lo exige, pero presente para lectores de pantalla).

---

## 2. Remediación técnica en PDF etiquetado (PDF/UA)

Cuando solo se dispone del PDF o hay que pulir el resultado tras exportar:

### Metadatos y configuración inicial
- **Título (`10.2.4.2`):** Rellenar `Propiedades del documento > Descripción > Título` y en `Vista inicial > Mostrar` seleccionar **Título del documento** (`DisplayDocTitle = true`).
- **Idioma (`10.3.1.1`):** Establecer el idioma en `Propiedades del documento > Avanzadas > Idioma` (ej. `es-ES`).
- **Orden de tabulación (`10.2.4.3`):** En propiedades de todas las páginas, fijar orden de tabulación en **Usar estructura del documento** (`/Tabs /S`).
- **Identificador PDF/UA:** Si se busca conformidad PDF/UA-1 completa, incluir el metadato XMP `pdfuaid:part = 1`.

### Estructura del árbol de etiquetas (`10.1.3.1`, `10.1.3.2`, `10.4.1.1`)
- **Raíz y encabezados:** Un nodo raíz `<Document>` con jerarquía lógica `H1` → `H2` → `H3`. No anidar `H2` dentro de `P`.
- **Artefactos (`Artifact`):** Sacar del árbol de etiquetas (convertir en artefacto) los encabezados repetidos, pies de página, números de página, líneas separadoras, fondos y marcas de agua.
- **Listas:** Estructura estricta:
  ```text
  <L>
    <LI>
      <Lbl> (viñeta o número)
      <LBody> (texto del elemento)
  ```
- **Tablas de datos:**
  ```text
  <Table>
    <TR>
      <TH> (con atributo Scope = Column o Row)
    <TR>
      <TD>
  ```
  - Si la tabla tiene encabezados multinivel o celdas combinadas (`ColSpan`/`RowSpan`), asignar `ID` a los `<TH>` y enlazarlos mediante el atributo `Headers` en los `<TD>`.
- **Imágenes (`10.1.1.1`):** Etiqueta `<Figure>` con texto alternativo (`Alt`) y cuadro delimitador (`BBox`) si lo requiere el validador.
- **Enlaces (`10.2.1.1`, `10.2.4.4`):** Cada etiqueta `<Link>` debe contener el texto visible del enlace **y** su referencia de objeto `<Link - OBJR>` apuntando a la anotación.
- **Formularios (`10.4.1.2`):** Cada campo debe estar dentro de una etiqueta `<Form>` con su `<Form - OBJR>` y tener definida la descripción emergente (`TU` / Tooltip).

---

## 3. Verificación final recomendada

1. **Validación automática PDF/UA:**
   - **PAC 2024 (PDF Accessibility Checker):** comprobar pestaña *PDF/UA* y *WCAG*, además de la vista previa de **Lector de pantalla** para verificar el orden de lectura real.
   - **veraPDF:** validación estricta de sintaxis PDF/UA-1 / PDF/UA-2.
2. **Revisión visual:**
   - Comprobar contrastes de texto y gráficos con **Colour Contrast Analyser (CCA)**.
3. **Prueba con lector de pantalla:**
   - Abrir en Adobe Acrobat Reader o navegador y probar con **NVDA** (Windows) o **VoiceOver** (macOS): navegación por encabezados (`H`), tablas (`T`) y enlaces (`K`).
