from pathlib import Path
import re
from datetime import datetime
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
COLLECTIONS = {
    "Themes": "themes-cards.md",
    "Countries & Economies": "countries-economies-cards.md",
    "Markets": "markets-cards.md",
    "Firms": "firms-cards.md",
    "Assets": "assets-cards.md",
}
OUTPUT = ROOT / "_generated"
DATE_FORMATS = ("%d %B %Y", "%Y-%m-%d", "%Y/%m/%d")


def strip_front_matter(text):
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            return parts[2]
    return text


def yaml_scalar(text, key):
    match = re.search(r"(?m)^" + re.escape(key) + r":\\s*(.*?)\\s*$", text)
    if not match:
        return None
    value = match.group(1).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        value = value[1:-1]
    return value or None


def parse_date(value):
    if not value:
        return None
    value = value.strip().strip('"\\'')
    for date_format in DATE_FORMATS:
        try:
            return datetime.strptime(value, date_format).date()
        except ValueError:
            pass
    return None


def latest_note_date(source):
    # Research files can contain several dated entries. Use the newest entry
    # date so the whole file is positioned by its most recent research update.
    dates = []
    meta_blocks = re.findall(
        r'<p\\b[^>]*class=["\\'][^"\\']*\\bresearch-entry-meta\\b[^"\\']*["\\'][^>]*>(.*?)</p>',
        source,
        flags=re.IGNORECASE | re.DOTALL,
    )
    for block in meta_blocks:
        match = re.search(r"(\\d{1,2}\\s+[A-Za-z]+\\s+\\d{4})", block)
        if match:
            parsed = parse_date(match.group(1))
            if parsed:
                dates.append(parsed)

    if dates:
        return max(dates)

    # Fallback for files using YAML date metadata instead of an in-body label.
    for key in ("date-modified", "date_modified", "date"):
        parsed = parse_date(yaml_scalar(source, key))
        if parsed:
            return parsed
    return None


def infer_title(path, source):
    title = yaml_scalar(source, "title")
    if title:
        return title
    for line in strip_front_matter(source).splitlines():
        heading = re.match(r"^#\\s+(.+?)\\s*#*\\s*$", line.strip())
        if heading:
            return heading.group(1).strip()
    return path.stem.replace("_", " ").strip()


def infer_description(source):
    in_fence = False
    for raw in strip_front_matter(source).splitlines():
        line = raw.strip()
        if line.startswith("~~~") or line.startswith(chr(96) * 3):
            in_fence = not in_fence
            continue
        if in_fence or not line or line.startswith("#") or line.startswith(">"):
            continue
        if line.startswith("<") or line.startswith("![") or line.startswith("["):
            continue
        line = line.replace(chr(96), "").replace("*", "").replace("_", "")
        line = re.sub(r"\\s+", " ", line).strip()
        if line:
            return line[:220] + ("…" if len(line) > 220 else "")
    return ""


def discover(folder):
    docs = []
    if not folder.exists():
        return docs
    for path in folder.rglob("*.qmd"):
        if path.name.lower() == "index.qmd":
            continue
        try:
            source = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            continue
        if source.strip():
            docs.append((path, source, latest_note_date(source)))
    # Newest dated research first. Undated files remain at the bottom.
    return sorted(
        docs,
        key=lambda item: (
            item[2] is not None,
            item[2] or datetime.min.date(),
            item[0].as_posix().casefold(),
        ),
        reverse=True,
    )


def render_collection(name, output_name):
    folder = ROOT / name
    cards = []
    for path, source, note_date in discover(folder):
        title = infer_title(path, source)
        description = infer_description(source)
        relative = path.relative_to(folder).as_posix()
        href = quote(relative, safe="/-._~()")
        cards.append("::: {.research-card}")
        if note_date:
            cards.append(
                f'<div class="research-card-date">LATEST NOTE · {note_date.strftime("%d %B %Y").upper()}</div>'
            )
        cards.append(f"[**{title}**]({href}){{.research-card-title}}")
        if description:
            cards.extend(["", description])
        cards.extend([":::", ""])

    if not cards:
        cards = ["::: {.empty-collection}", "No research notes have been added to this collection yet.", ":::", ""]
    content = ["::: {.research-grid}", *cards, ":::", ""]
    (OUTPUT / output_name).write_text("\\n".join(content), encoding="utf-8")


def main():
    OUTPUT.mkdir(exist_ok=True)
    for collection, output_name in COLLECTIONS.items():
        render_collection(collection, output_name)
    print("Generated research catalogs sorted by latest note date (newest first).")


if __name__ == "__main__":
    main()
