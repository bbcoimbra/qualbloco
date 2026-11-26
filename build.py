# /// script
# requires-python = ">=3.11"
# dependencies = ["pdfplumber"]
# ///
"""Build a searchable HTML table from the "Lista de Blocos" PDF.

Usage:
    uv run --no-project --with pdfplumber python -I build.py <pdf> docs

The script writes four files to <out_dir> (docs/ is the GitHub Pages site):
    index.html                         standalone page with a search field
    data/lista-de-blocos-2027.csv      the same rows as CSV (UTF-8)
    data/lista-de-blocos-2027.json     the same rows as JSON
    data/lista-de-blocos-2027.pdf      an exact copy of the source PDF

The source PDF can be the copy in docs/data/ itself.

The script stops with an error if the PDF layout is not the expected one.
"""

import csv
import filecmp
import shutil
import datetime as dt
import json
import re
import sys
from html import escape
from pathlib import Path

import pdfplumber

# The site URL, for the link-preview tags and the canonical link. It must end with "/".
SITE_URL = "https://qualbloco.com.br/"

# The PDF copy in data/ keeps the original file name for the download.
PDF_NAME = "Publicação DO 26112026 - Lista_de_Blocos.pdf"

# Google Tag Manager container ID, for example "GTM-ABC1234". The container GTM-TR7WG2WC (version 2)
# sends data to the GA4 streams G-NRJYRWE0F5 and G-GWYPTDYCTS. Do not add a second container that sends
# to the same streams: each visit would count two times. Use GTM_CONTAINER_ID or GA_MEASUREMENT_ID, not both.
# Empty: the page has no Tag Manager code.
GTM_CONTAINER_ID = "GTM-TR7WG2WC"

# Google Analytics 4 measurement ID, for example "G-ABC123XYZ9", for GA4 without Tag Manager.
# Empty: the page has no direct GA4 code.
GA_MEASUREMENT_ID = ""

# Google AdSense publisher ID: "ca-pub-" and 16 digits.
# Empty: the page has no AdSense code, and the build writes no ads.txt.
ADSENSE_CLIENT = "ca-pub-2886980295110566"

# AdSense ad unit ID (digits) of the small ad slot in the footer. It needs ADSENSE_CLIENT.
# Empty: the footer has no ad slot.
ADSENSE_FOOTER_SLOT = ""

# Privacy page (privacidade.html). Its sections follow the Google IDs above.
# Change PRIVACY_UPDATED (dd/mm/yyyy) each time that the policy text changes, also when a Google ID changes.
PRIVACY_UPDATED = "26/11/2026"
# The person or company that runs the site, as the policy names it. Empty: the policy gives no name.
OPERATOR_NAME = ""
# How visitors contact the person who runs the site: a "https://" or "mailto:" URL, and the text before it.
CONTACT_URL = "https://github.com/bbcoimbra/qualbloco/issues"
CONTACT_LABEL = "abra uma issue no repositório do site no GitHub"

HEADER = [
    "nº",
    "Subprefeitura",
    "ID 2027",
    "Bloco",
    "Data desfile",
    "Trajeto",
    "Horário Início\nConcentração",
    "Horário Início\nDesfile",
    "Horário Término Desfile",
]

# The source writes the same period with two capitalizations.
PERIODS = {
    "pré carnaval": "Pré Carnaval",
    "período carnaval": "Período Carnaval",
    "pós carnaval": "Pós Carnaval",
}

# Source errors to correct after extraction: (nº, column index in OUT_COLS, old text, new text, count).
# The build stops if a cell does not contain the old text the given number of times.
CORRECTIONS = [
    ("377", 6, "R. Arthur de Azevedo", "R. Artur de Azevedo", 2),
    ("378", 6, "R. Arthur de Azevedo", "R. Artur de Azevedo", 2),
]

OUT_COLS = [
    "nº",
    "Subprefeitura",
    "ID 2027",
    "Bloco",
    "Data desfile",
    "Período",
    "Trajeto",
    "Horário Início Concentração",
    "Horário Início Desfile",
    "Horário Término Desfile",
]


def clean(cell: str) -> str:
    # Keep a hyphen at a line end ("LEMBRO-\nstereobloco"), join other breaks with a space.
    cell = re.sub(r"(?<=\S-)\n", "", cell)
    return re.sub(r"\s+", " ", cell).strip()


def extract(pdf_path: Path) -> tuple[list[list[str]], int, int]:
    rows: list[list[str]] = []
    recased = 0
    with pdfplumber.open(pdf_path) as pdf:
        pages = len(pdf.pages)
        for page_no, page in enumerate(pdf.pages, 1):
            tables = page.extract_tables()
            if len(tables) != 1:
                sys.exit(f"page {page_no}: expected 1 table, found {len(tables)}")
            for raw in tables[0]:
                if raw == HEADER:
                    continue
                if len(raw) != 9 or any(c is None or not c.strip() for c in raw):
                    sys.exit(f"page {page_no}: unexpected row {raw!r}")
                c = [clean(x) for x in raw]
                m = re.fullmatch(r"(\d{2}/\d{2}/\d{4}) (.+)", c[4])
                if not m or m.group(2).lower() not in PERIODS:
                    sys.exit(f"page {page_no}: unexpected date cell {c[4]!r}")
                period = PERIODS[m.group(2).lower()]
                recased += period != m.group(2)
                for t in c[6:9]:
                    if not re.fullmatch(r"\d{2}:\d{2}", t):
                        sys.exit(f"page {page_no}: unexpected time {t!r}")
                rows.append([c[0], c[1], c[2], c[3], m.group(1), period, c[5], c[6], c[7], c[8]])

    by_number = {r[0]: r for r in rows}
    for number, col, old, new, n in CORRECTIONS:
        cell = by_number[number][col]
        if cell.count(old) != n:
            sys.exit(f"correction for nº {number}: expected {n}x {old!r} in {cell!r}")
        by_number[number][col] = cell.replace(old, new)

    numbers = [int(r[0]) for r in rows]
    if numbers != list(range(1, len(rows) + 1)):
        sys.exit("the nº column is not continuous from 1")
    ids = [r[2] for r in rows]
    if len(set(ids)) != len(ids):
        sys.exit("the ID 2027 column has duplicates")
    return rows, pages, recased


def check_google_ids() -> None:
    if GTM_CONTAINER_ID and not re.fullmatch(r"GTM-[A-Z0-9]{4,}", GTM_CONTAINER_ID):
        sys.exit(f"GTM_CONTAINER_ID {GTM_CONTAINER_ID!r} is not a Tag Manager ID (GTM-...)")
    if GTM_CONTAINER_ID and GA_MEASUREMENT_ID:
        sys.exit("set GTM_CONTAINER_ID or GA_MEASUREMENT_ID, not both: each visit would count two times")
    if GA_MEASUREMENT_ID and not re.fullmatch(r"G-[A-Z0-9]{4,}", GA_MEASUREMENT_ID):
        sys.exit(f"GA_MEASUREMENT_ID {GA_MEASUREMENT_ID!r} is not a GA4 ID (G-...)")
    if ADSENSE_CLIENT and not re.fullmatch(r"ca-pub-\d{16}", ADSENSE_CLIENT):
        sys.exit(f"ADSENSE_CLIENT {ADSENSE_CLIENT!r} is not an AdSense publisher ID (ca-pub- and 16 digits)")
    if ADSENSE_FOOTER_SLOT and not ADSENSE_CLIENT:
        sys.exit("ADSENSE_FOOTER_SLOT needs ADSENSE_CLIENT")
    if ADSENSE_FOOTER_SLOT and not re.fullmatch(r"\d{6,}", ADSENSE_FOOTER_SLOT):
        sys.exit(f"ADSENSE_FOOTER_SLOT {ADSENSE_FOOTER_SLOT!r} is not an ad unit ID (digits)")


def check_privacy_settings() -> None:
    if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", PRIVACY_UPDATED):
        sys.exit(f"PRIVACY_UPDATED {PRIVACY_UPDATED!r} is not dd/mm/yyyy")
    if not re.fullmatch(r"(https://|mailto:)\S+", CONTACT_URL):
        sys.exit(f"CONTACT_URL {CONTACT_URL!r} must start with https:// or mailto:")
    if not CONTACT_LABEL.strip():
        sys.exit("CONTACT_LABEL is empty")


def render_privacy(out_dir: Path) -> None:
    html = (Path(__file__).parent / "privacy-template.html").read_text(encoding="utf-8")
    html = apply_blocks(html, {
        "operator": bool(OPERATOR_NAME),
        "no-third-party": not (GTM_CONTAINER_ID or GA_MEASUREMENT_ID or ADSENSE_CLIENT),
        "analytics": bool(GTM_CONTAINER_ID or GA_MEASUREMENT_ID),
        "gtm": bool(GTM_CONTAINER_ID),
        "adsense": bool(ADSENSE_CLIENT),
        "google": bool(GTM_CONTAINER_ID or GA_MEASUREMENT_ID or ADSENSE_CLIENT),
    })
    values = {
        "__SITE_URL__": SITE_URL,
        "__UPDATED__": PRIVACY_UPDATED,
        "__OPERATOR__": escape(OPERATOR_NAME),
        "__CONTACT_LABEL__": escape(CONTACT_LABEL),
        "__CONTACT_URL__": escape(CONTACT_URL),
        "__CONTACT_TEXT__": escape(CONTACT_URL.removeprefix("mailto:")),
    }
    for k, v in values.items():
        html = html.replace(k, v)
    if re.search(r"__[A-Z][A-Z_]*__", html):
        sys.exit("privacy template has an unfilled placeholder")
    (out_dir / "privacidade.html").write_text(html, encoding="utf-8")


def apply_blocks(html: str, enabled: dict[str, bool]) -> str:
    """Keep or remove each "<!-- BEGIN name -->" ... "<!-- END name -->" block of the template."""
    for name, on in enabled.items():
        pattern = re.compile(rf"[ \t]*<!-- BEGIN {name} -->\n(.*?)[ \t]*<!-- END {name} -->\n", re.S)
        if len(pattern.findall(html)) != 1:
            sys.exit(f"template: expected one {name} block")
        html = pattern.sub(lambda m: m.group(1) if on else "", html)
    return html


def main() -> None:
    check_google_ids()
    check_privacy_settings()
    pdf_path, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    rows, pages, recased = extract(pdf_path)

    data_dir = out_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    pdf_copy = data_dir / "lista-de-blocos-2027.pdf"
    if not (pdf_copy.exists() and pdf_copy.samefile(pdf_path)):
        shutil.copyfile(pdf_path, pdf_copy)
    if not filecmp.cmp(pdf_path, pdf_copy, shallow=False):
        sys.exit(f"{pdf_copy} is not an exact copy of {pdf_path}")
    with open(data_dir / "lista-de-blocos-2027.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(OUT_COLS)
        w.writerows(rows)
    with open(data_dir / "lista-de-blocos-2027.json", "w", encoding="utf-8") as f:
        json.dump([dict(zip(OUT_COLS, r)) for r in rows], f, ensure_ascii=False, indent=1)

    dates = sorted({r[4] for r in rows}, key=lambda d: dt.datetime.strptime(d, "%d/%m/%Y"))
    meta = {
        "rows": len(rows),
        "pages": pages,
        "subs": len({r[1] for r in rows}),
        "dates": len(dates),
        "first": dates[0],
        "last": dates[-1],
        "recased": recased,
    }
    # "<" is escaped so that the JSON cannot close the script element.
    payload = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    html = (Path(__file__).parent / "template.html").read_text(encoding="utf-8")
    html = apply_blocks(html, {
        "gtm": bool(GTM_CONTAINER_ID),
        "gtm-noscript": bool(GTM_CONTAINER_ID),
        "analytics": bool(GA_MEASUREMENT_ID),
        "adsense": bool(ADSENSE_CLIENT),
        "ad-footer": bool(ADSENSE_FOOTER_SLOT),
    })
    html = html.replace("__GTM_ID__", GTM_CONTAINER_ID).replace("__GA_ID__", GA_MEASUREMENT_ID).replace("__ADSENSE_CLIENT__", ADSENSE_CLIENT)
    html = html.replace("__ADSENSE_SLOT__", ADSENSE_FOOTER_SLOT)
    html = html.replace("__DATA__", payload)
    html = html.replace("__SITE_URL__", SITE_URL).replace("__PDF_NAME__", escape(PDF_NAME))
    fixes = {}
    for number, col, old, new, _ in CORRECTIONS:
        fixes.setdefault((col, old, new), []).append(number)
    items = "".join(
        f"<li>Erro da fonte corrigido na coluna “{escape(OUT_COLS[col])}”, linhas {' e '.join(nums)}: "
        f"“{escape(old)}” aparece como “{escape(new)}”.</li>"
        for (col, old, new), nums in fixes.items()
    )
    html = html.replace("__CORRECTIONS__", items)
    for k, v in meta.items():
        html = html.replace(f"__{k.upper()}__", str(v))
    if re.search(r"__[A-Z][A-Z_]*__", html):
        sys.exit("template has an unfilled placeholder")
    (out_dir / "index.html").write_text(html, encoding="utf-8")
    render_privacy(out_dir)

    # AdSense reads ads.txt at the root of the domain. f08c47fec0942fa0 is the Google certification ID.
    ads_txt = out_dir / "ads.txt"
    if ADSENSE_CLIENT:
        ads_txt.write_text(f"google.com, {ADSENSE_CLIENT.removeprefix('ca-')}, DIRECT, f08c47fec0942fa0\n")
    elif ads_txt.exists():
        ads_txt.unlink()
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main()
