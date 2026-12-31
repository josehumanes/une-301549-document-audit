#!/usr/bin/env python3
"""
Inspección técnica de accesibilidad en archivos PDF
orientada a la norma UNE-EN 301 549 (Capítulo 10) y PDF/UA (ISO 14289-1).

Uso:
    uv run --with pypdf python scripts/inspect_pdf.py ruta/al/archivo.pdf
    python scripts/inspect_pdf.py ruta/al/archivo.pdf --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

try:
    from pypdf import PdfReader
    from pypdf.generic import ArrayObject, DictionaryObject, IndirectObject
except ImportError:
    print(
        "Error: falta la librería 'pypdf'. Ejecuta con:\n"
        "  uv run --with pypdf python scripts/inspect_pdf.py <archivo.pdf>\n"
        "o instala con: pip install pypdf",
        file=sys.stderr,
    )
    sys.exit(2)


FILENAME_ALT_RE = re.compile(
    r"(\.(png|jpe?g|gif|webp|svg|bmp|tiff?|pdf|eps)\b"
    r"|^(img|dsc|pxl|vid|screenshot|captura(\s+de\s+pantalla)?)[\s_-]*\d*"
    r"|^[a-zA-Z]:\\"
    r"|^https?://)",
    re.IGNORECASE,
)

GENERIC_ALTS = {
    "imagen",
    "image",
    "foto",
    "photo",
    "picture",
    "figura",
    "figure",
    "gráfico",
    "grafico",
    "chart",
    "icono",
    "icon",
    "ilustración",
    "ilustracion",
    "diagrama",
    "diagram",
    "sin título",
    "sin titulo",
    "untitled",
    "placeholder",
}


def classify_suspicious_alt(alt_text: str) -> str | None:
    cleaned = re.sub(r"\s+", " ", alt_text).strip()
    lower = cleaned.lower()
    if lower in GENERIC_ALTS:
        return "texto genérico"
    if re.fullmatch(r"\d+", cleaned):
        return "solo números"
    if FILENAME_ALT_RE.search(cleaned):
        return "nombre de archivo/ruta"
    return None


def resolve(obj: Any) -> Any:
    if isinstance(obj, IndirectObject):
        return obj.get_object()
    return obj


def iter_kids(kids: Any) -> list[Any]:
    kids = resolve(kids)
    if kids is None:
        return []
    if isinstance(kids, ArrayObject):
        return list(kids)
    return [kids]


def has_content_or_mcid(node: DictionaryObject, depth: int = 0) -> bool:
    """Comprueba si un nodo de estructura contiene algún MCID, OBJR o texto real."""
    if depth > 20:
        return False
    if node.get("/ActualText") or node.get("/Alt"):
        return True
    for child in iter_kids(node.get("/K")):
        c = resolve(child)
        if isinstance(c, int):
            return True
        if isinstance(c, DictionaryObject):
            ctype = str(c.get("/Type", ""))
            if ctype in ("/MCR", "/OBJR"):
                return True
            if has_content_or_mcid(c, depth + 1):
                return True
    return False


def has_child_tag(node: DictionaryObject, target_tag: str) -> bool:
    for child in iter_kids(node.get("/K")):
        c = resolve(child)
        if isinstance(c, DictionaryObject) and str(c.get("/S", "")).lstrip("/") == target_tag:
            return True
    return False


def has_objr_descendant(node: DictionaryObject, depth: int = 0) -> bool:
    if depth > 10:
        return False
    for child in iter_kids(node.get("/K")):
        c = resolve(child)
        if isinstance(c, DictionaryObject):
            if str(c.get("/Type", "")) == "/OBJR":
                return True
            if has_objr_descendant(c, depth + 1):
                return True
    return False


def extract_xmp_pdfua(root: DictionaryObject) -> str | None:
    meta = resolve(root.get("/Metadata"))
    if meta is None:
        return None
    try:
        raw = meta.get_data()
        text = raw.decode("utf-8", errors="ignore")
        match = re.search(r"pdfuaid:part[^>]*>(\d+)<", text)
        if match:
            return f"PDF/UA-{match.group(1)}"
        match_attr = re.search(r'pdfuaid:part=["\'](\d+)["\']', text)
        if match_attr:
            return f"PDF/UA-{match_attr.group(1)}"
    except Exception:
        return None
    return None


def walk_struct_tree(
    node: Any,
    tag_counts: Counter[str],
    headings: list[str],
    list_item_counts: list[int],
    figure_alts: list[str],
    stats: dict[str, int],
    visited: set[tuple[int, int]],
    depth: int = 0,
) -> None:
    if depth > 200:
        return

    if isinstance(node, IndirectObject):
        key = (node.idnum, node.generation)
        if key in visited:
            return
        visited.add(key)
        node = node.get_object()

    if isinstance(node, ArrayObject):
        for item in node:
            walk_struct_tree(
                item,
                tag_counts,
                headings,
                list_item_counts,
                figure_alts,
                stats,
                visited,
                depth + 1,
            )
        return

    if not isinstance(node, DictionaryObject):
        return

    s_val = node.get("/S")
    if s_val is not None:
        tag = str(s_val).lstrip("/")
        tag_counts[tag] += 1

        if re.fullmatch(r"H[1-6]", tag):
            headings.append(tag)
            if not has_content_or_mcid(node):
                stats["empty_headings"] += 1

        if tag == "L":
            direct_li = sum(
                1
                for child in iter_kids(node.get("/K"))
                if isinstance(resolve(child), DictionaryObject)
                and str(resolve(child).get("/S", "")).lstrip("/") == "LI"
            )
            list_item_counts.append(direct_li)

        if tag == "LI":
            stats["li_total"] += 1
            if not has_child_tag(node, "LBody"):
                stats["li_without_lbody"] += 1

        if tag == "Figure":
            stats["figures_total"] += 1
            alt = node.get("/Alt")
            alt_str = str(alt).strip() if alt is not None else ""
            if not alt_str:
                stats["figures_missing_alt"] += 1
            else:
                figure_alts.append(alt_str)

        if tag == "Link":
            stats["links_total"] += 1
            if not has_objr_descendant(node):
                stats["links_missing_objr"] += 1

        if tag == "Form":
            stats["forms_total"] += 1
            if not has_objr_descendant(node):
                stats["forms_missing_objr"] += 1

        if tag == "TH":
            stats["th_total"] += 1
            attrs = resolve(node.get("/A"))
            has_scope = False
            if isinstance(attrs, DictionaryObject) and "/Scope" in attrs:
                has_scope = True
            elif isinstance(attrs, ArrayObject):
                for a in attrs:
                    a_obj = resolve(a)
                    if isinstance(a_obj, DictionaryObject) and "/Scope" in a_obj:
                        has_scope = True
                        break
            if has_scope:
                stats["th_with_scope"] += 1

    kids = node.get("/K")
    if kids is not None:
        walk_struct_tree(
            kids,
            tag_counts,
            headings,
            list_item_counts,
            figure_alts,
            stats,
            visited,
            depth + 1,
        )


def detect_heading_skips(headings: list[str]) -> list[str]:
    skips: list[str] = []
    prev_level: int | None = None
    for h in headings:
        level = int(h[1:])
        if prev_level is not None and level > prev_level + 1:
            skips.append(f"H{prev_level} -> H{level}")
        prev_level = level
    return skips


def inspect_pdf(pdf_path: Path) -> dict[str, Any]:
    reader = PdfReader(str(pdf_path))
    root = resolve(reader.trailer["/Root"])
    num_pages = len(reader.pages)

    # Metadatos
    meta = reader.metadata or {}
    title = (meta.title or "").strip() if hasattr(meta, "title") else ""

    viewer_prefs = resolve(root.get("/ViewerPreferences"))
    display_doc_title = False
    if isinstance(viewer_prefs, DictionaryObject):
        display_doc_title = bool(viewer_prefs.get("/DisplayDocTitle", False))

    lang_raw = root.get("/Lang")
    lang = str(lang_raw).strip() if lang_raw is not None else ""

    mark_info = resolve(root.get("/MarkInfo"))
    marked = False
    if isinstance(mark_info, DictionaryObject):
        marked = bool(mark_info.get("/Marked", False))

    struct_tree = resolve(root.get("/StructTreeRoot"))
    has_struct_tree = isinstance(struct_tree, DictionaryObject)
    pdfua_id = extract_xmp_pdfua(root)

    # Orden de tabulación (/Tabs /S), anotaciones de enlace y muestra de texto
    pages_with_tabs_s = 0
    link_annotations = 0
    sample_text_chars = 0
    for idx, page in enumerate(reader.pages):
        if str(page.get("/Tabs", "")) == "/S":
            pages_with_tabs_s += 1
        annots = resolve(page.get("/Annots"))
        if isinstance(annots, ArrayObject):
            for annot in annots:
                a_obj = resolve(annot)
                if isinstance(a_obj, DictionaryObject) and str(a_obj.get("/Subtype", "")) == "/Link":
                    link_annotations += 1
        if idx < 5:
            try:
                sample_text_chars += len((page.extract_text() or "").strip())
            except Exception:
                pass

    likely_scanned = sample_text_chars < 30 and num_pages > 0

    # Recorrido de etiquetas
    tag_counts: Counter[str] = Counter()
    headings: list[str] = []
    list_item_counts: list[int] = []
    figure_alts: list[str] = []
    stats = {
        "empty_headings": 0,
        "li_total": 0,
        "li_without_lbody": 0,
        "figures_total": 0,
        "figures_missing_alt": 0,
        "links_total": 0,
        "links_missing_objr": 0,
        "forms_total": 0,
        "forms_missing_objr": 0,
        "th_total": 0,
        "th_with_scope": 0,
    }
    if has_struct_tree:
        walk_struct_tree(
            struct_tree,
            tag_counts,
            headings,
            list_item_counts,
            figure_alts,
            stats,
            set(),
        )

    suspicious_alts: list[dict[str, str]] = []
    for alt_text in figure_alts:
        reason = classify_suspicious_alt(alt_text)
        if reason:
            suspicious_alts.append({"alt": alt_text, "motivo": reason})

    alt_freq = Counter(re.sub(r"\s+", " ", a).strip().lower() for a in figure_alts)
    repeated_alts = [
        {"alt": alt_norm, "count": count}
        for alt_norm, count in alt_freq.items()
        if count >= 2
    ]

    heading_skips = detect_heading_skips(headings)
    h1_count = sum(1 for h in headings if h == "H1")

    # Alertas preliminares mapeadas a UNE-EN 301 549
    findings: list[dict[str, str]] = []
    if likely_scanned:
        findings.append(
            {
                "une": "10.1.4.5 / 10.1.3.1",
                "severidad": "Crítica",
                "detalle": "Texto extraíble casi nulo en las primeras páginas: posible PDF escaneado sin OCR.",
            }
        )
    if not has_struct_tree:
        findings.append(
            {
                "une": "10.1.3.1 / 10.4.1.1",
                "severidad": "Crítica",
                "detalle": "El PDF no contiene árbol de etiquetas (/StructTreeRoot).",
            }
        )
    if not title:
        findings.append(
            {
                "une": "10.2.4.2",
                "severidad": "Alta",
                "detalle": "Falta el metadato de Título del documento.",
            }
        )
    if not display_doc_title:
        findings.append(
            {
                "une": "10.2.4.2",
                "severidad": "Media",
                "detalle": "DisplayDocTitle no está activado (el visor mostrará el nombre de archivo en lugar del título).",
            }
        )
    if not lang:
        findings.append(
            {
                "une": "10.3.1.1",
                "severidad": "Alta",
                "detalle": "No se ha declarado el idioma principal del documento (/Lang).",
            }
        )
    if pages_with_tabs_s < num_pages:
        findings.append(
            {
                "une": "10.2.4.3",
                "severidad": "Media",
                "detalle": f"Solo {pages_with_tabs_s}/{num_pages} páginas tienen orden de tabulación basado en estructura (/Tabs /S).",
            }
        )
    if stats["figures_missing_alt"] > 0:
        findings.append(
            {
                "une": "10.1.1.1",
                "severidad": "Alta",
                "detalle": f"{stats['figures_missing_alt']} de {stats['figures_total']} etiquetas <Figure> carecen de atributo /Alt.",
            }
        )
    if suspicious_alts:
        samples = ", ".join(
            f'"{item["alt"]}" ({item["motivo"]})' for item in suspicious_alts[:5]
        )
        findings.append(
            {
                "une": "10.1.1.1",
                "severidad": "Media",
                "detalle": f"{len(suspicious_alts)} etiquetas <Figure> tienen /Alt sospechoso: {samples}.",
            }
        )
    if repeated_alts:
        samples = ", ".join(
            f'"{item["alt"]}" (x{item["count"]})' for item in repeated_alts[:5]
        )
        findings.append(
            {
                "une": "10.1.1.1",
                "severidad": "Baja",
                "detalle": f"Textos /Alt repetidos en varias figuras (revisar si describen imágenes distintas): {samples}.",
            }
        )
    if h1_count > 1:
        findings.append(
            {
                "une": "10.1.3.1 / 10.2.4.6",
                "severidad": "Media",
                "detalle": f"Se detectaron {h1_count} etiquetas <H1> (revisar si existe un encabezado principal duplicado o vacío).",
            }
        )
    if stats["empty_headings"] > 0:
        findings.append(
            {
                "une": "10.1.3.1 / 10.2.4.6",
                "severidad": "Media",
                "detalle": f"Se detectaron {stats['empty_headings']} encabezados (<H1>-<H6>) vacíos sin contenido.",
            }
        )
    if heading_skips:
        findings.append(
            {
                "une": "10.1.3.1 / 10.2.4.6",
                "severidad": "Media",
                "detalle": f"Saltos de nivel en encabezados detectados: {', '.join(heading_skips[:10])}.",
            }
        )
    if stats["li_without_lbody"] > 0:
        findings.append(
            {
                "une": "10.1.3.1 / 10.4.1.1",
                "severidad": "Media",
                "detalle": f"{stats['li_without_lbody']} de {stats['li_total']} elementos <LI> no contienen etiqueta <LBody>.",
            }
        )
    if tag_counts.get("Table", 0) > 0 and stats["th_total"] == 0:
        findings.append(
            {
                "une": "10.1.3.1",
                "severidad": "Alta",
                "detalle": f"Se detectaron {tag_counts['Table']} tablas (<Table>) pero ninguna celda de encabezado (<TH>).",
            }
        )
    elif stats["th_total"] > 0 and stats["th_with_scope"] < stats["th_total"]:
        findings.append(
            {
                "une": "10.1.3.1",
                "severidad": "Media",
                "detalle": f"Solo {stats['th_with_scope']} de {stats['th_total']} celdas <TH> tienen atributo Scope definido.",
            }
        )
    if stats["links_missing_objr"] > 0:
        findings.append(
            {
                "une": "10.2.1.1 / 10.4.1.1",
                "severidad": "Alta",
                "detalle": f"{stats['links_missing_objr']} de {stats['links_total']} etiquetas <Link> carecen de referencia <OBJR>.",
            }
        )
    if link_annotations > 0 and stats["links_total"] == 0 and has_struct_tree:
        findings.append(
            {
                "une": "10.2.1.1 / 10.4.1.1",
                "severidad": "Alta",
                "detalle": f"Hay {link_annotations} anotaciones de enlace en el PDF pero 0 etiquetas <Link> en el árbol.",
            }
        )
    if stats["forms_missing_objr"] > 0:
        findings.append(
            {
                "une": "10.4.1.2",
                "severidad": "Alta",
                "detalle": f"{stats['forms_missing_objr']} de {stats['forms_total']} etiquetas <Form> carecen de referencia <OBJR>.",
            }
        )

    return {
        "file": str(pdf_path),
        "pages": num_pages,
        "metadata": {
            "title": title or None,
            "display_doc_title": display_doc_title,
            "lang": lang or None,
            "marked": marked,
            "has_struct_tree": has_struct_tree,
            "encrypted": reader.is_encrypted,
            "pdfua_identifier": pdfua_id,
            "pages_with_tabs_structure": f"{pages_with_tabs_s}/{num_pages}",
            "likely_scanned_without_ocr": likely_scanned,
        },
        "structure_summary": {
            "total_tags": sum(tag_counts.values()),
            "headings_sequence": headings[:30],
            "h1_count": h1_count,
            "empty_headings": stats["empty_headings"],
            "heading_skips": heading_skips,
            "figures_total": stats["figures_total"],
            "figures_missing_alt": stats["figures_missing_alt"],
            "figures_suspicious_alt": suspicious_alts[:20],
            "figures_repeated_alt": repeated_alts[:20],
            "tables": tag_counts.get("Table", 0),
            "th_total": stats["th_total"],
            "th_with_scope": stats["th_with_scope"],
            "lists": tag_counts.get("L", 0),
            "list_items_per_list": list_item_counts[:20],
            "li_without_lbody": stats["li_without_lbody"],
            "links": stats["links_total"],
            "link_annotations": link_annotations,
            "links_missing_objr": stats["links_missing_objr"],
            "forms": stats["forms_total"],
            "forms_missing_objr": stats["forms_missing_objr"],
            "top_tags": dict(tag_counts.most_common(15)),
        },
        "automated_findings": findings,
    }


def print_human_report(data: dict[str, Any]) -> None:
    m = data["metadata"]
    s = data["structure_summary"]
    print(f"=== Inspección PDF (UNE-EN 301 549): {data['file']} ===")
    print(f"Páginas: {data['pages']}")
    print("\n[Metadatos y configuración]")
    print(f"  - Título: {m['title'] or 'NO DEFINIDO'}")
    print(f"  - DisplayDocTitle: {'Sí' if m['display_doc_title'] else 'No'}")
    print(f"  - Idioma (/Lang): {m['lang'] or 'NO DEFINIDO'}")
    print(f"  - Etiquetado (/StructTreeRoot): {'Sí' if m['has_struct_tree'] else 'No'}")
    print(f"  - Marked (/MarkInfo): {'Sí' if m['marked'] else 'No'}")
    print(f"  - Cifrado: {'Sí' if m['encrypted'] else 'No'}")
    print(f"  - Identificador PDF/UA: {m['pdfua_identifier'] or 'No presente'}")
    print(f"  - Orden de tabulación (/Tabs /S): {m['pages_with_tabs_structure']}")
    print(f"  - Posible escaneo sin OCR: {'Sí' if m['likely_scanned_without_ocr'] else 'No'}")

    print("\n[Resumen del árbol de etiquetas]")
    print(f"  - Total de nodos etiquetados: {s['total_tags']}")
    print(f"  - Encabezados (primeros 30): {', '.join(s['headings_sequence']) or 'Ninguno'}")
    print(f"  - Saltos de encabezados: {', '.join(s['heading_skips']) or 'Ninguno'} | Vacíos: {s['empty_headings']}")
    print(
        f"  - Figuras (<Figure>): {s['figures_total']} "
        f"(sin /Alt: {s['figures_missing_alt']}, "
        f"/Alt sospechoso: {len(s['figures_suspicious_alt'])}, "
        f"/Alt repetidos: {len(s['figures_repeated_alt'])})"
    )
    print(f"  - Tablas (<Table>): {s['tables']} | <TH>: {s['th_total']} (con Scope: {s['th_with_scope']})")
    list_detail = ", ".join(f"L#{i+1}:{n}" for i, n in enumerate(s["list_items_per_list"])) or "Ninguna"
    print(f"  - Listas (<L>): {s['lists']} ({list_detail}) | <LI> sin <LBody>: {s['li_without_lbody']}")
    print(
        f"  - Enlaces (<Link>): {s['links']} (anotaciones: {s['link_annotations']}, sin OBJR: {s['links_missing_objr']})"
    )
    print(f"  - Formularios (<Form>): {s['forms']} (sin OBJR: {s['forms_missing_objr']})")

    print("\n[Alertas automáticas UNE-EN 301 549]")
    if not data["automated_findings"]:
        print("  - Sin alertas automáticas críticas. Requiere verificación manual/visual y PAC 2024.")
    else:
        for f in data["automated_findings"]:
            print(f"  - [{f['severidad']}] UNE {f['une']}: {f['detalle']}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Inspección técnica rápida de accesibilidad PDF (UNE-EN 301 549)."
    )
    parser.add_argument("pdf", type=Path, help="Ruta al archivo PDF a inspeccionar")
    parser.add_argument("--json", action="store_true", help="Devolver resultado en formato JSON")
    args = parser.parse_args()

    if not args.pdf.exists():
        print(f"Error: no existe el archivo '{args.pdf}'", file=sys.stderr)
        return 1

    data = inspect_pdf(args.pdf)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print_human_report(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
