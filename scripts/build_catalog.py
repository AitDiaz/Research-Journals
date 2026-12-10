from pathlib import Path
import re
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


def strip_front_matter(text):
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            return parts[2]
    return text


def yaml_scalar(text, key):
    match = re.search(r"(?m)^" + re.escape(key) + r":\s*(.*?)\s*$", text)
    if not match:
        return None
    value = match.group(1).strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        value = value[1:-1]
    return value or None


def infer_title(path, source):
    title = yaml_scalar(source, "title")
    if title:
        return title
    for line in strip_front_matter(source).splitlines():
        heading = re.match(r"^#\s+(.+?)\s*#*\s*$", line.strip())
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
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            return line[:220] + ("…" if len(line) > 220 else "")
    return "Open this research note."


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
            docs.append((path, source))
    return sorted(docs, key=lambda item: item[0].as_posix().casefold())


def render_collection(name, output_name):
    folder = ROOT / name
    cards = []
    for path, source in discover(folder):
        title = infer_title(path, source)
        description = infer_description(source)
        relative = path.relative_to(folder).with_suffix(".html").as_posix()
        href = quote(relative, safe="/-._~()")
        cards.extend([
            "::: {.research-card}",
            f"[**{title}**]({href}.qmd){{.research-card-title}}",
            "",
            description,
            ":::",
            "",
        ])
    if not cards:
        cards = ["::: {.empty-collection}", "No research notes have been added to this collection yet.", ":::", ""]
    content = ["::: {.research-grid}", *cards, ":::", ""]
    (OUTPUT / output_name).write_text("\n".join(content), encoding="utf-8")


def main():
    OUTPUT.mkdir(exist_ok=True)
    for collection, output_name in COLLECTIONS.items():
        render_collection(collection, output_name)
    print("Generated research catalog fragments for all five collections.")


if __name__ == "__main__":
    main()
