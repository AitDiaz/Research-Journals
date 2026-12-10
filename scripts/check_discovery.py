from pathlib import Path
import tempfile
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_catalog import discover


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        assets = root / "Assets"
        nested = assets / "Equities" / "Nested Example.qmd"
        nested.parent.mkdir(parents=True)
        nested.write_text("# Nested example\n\nA test note.\n", encoding="utf-8")
        found = [p.relative_to(root).as_posix() for p, _, _ in discover(assets)]
        assert found == ["Assets/Equities/Nested Example.qmd"], found
    print("PASS: recursive discovery finds nested QMD files.")


if __name__ == "__main__":
    main()
