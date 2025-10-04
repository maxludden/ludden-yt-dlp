from json import dump, load
from pathlib import Path
from typing import Any, Dict

if __package__ in {None, ""}:
    # Allow running this module as a script without installing the package.
    import sys

    sys.path.append(str(Path(__file__).resolve().parent.parent))

from ludden_yt_dlp.__init__ import _progress, log

def get_metadata_from_list(
    metadata: Path = Path("static/json/meta.json"),
) -> Dict[int, Dict[str, Any]]:
    """Load metadata from a JSON file."""
    log.trace("Loading metadata from JSON file...")
    with metadata.open("r", encoding="utf-8") as f:
        data = load(f)
    log.info(f"Loaded metadata for {len(data)} episodes.")
    return data


def main() -> None:
    """Main function to demonstrate usage."""

    with _progress:
        fix_task = _progress.add_task("Reorganizing metadata...", total=18)
        with open("static/json/meta.json", "r", encoding="utf-8") as metadata_file:
            metadata = load(metadata_file)

        reorganized = {}
        for item in metadata:
            overall = item.get("overall")
            if overall is not None:
                reorganized[str(overall)] = item

            item["SourceFile"] = EpMeta(**item).sourcefile
            _progress.advance(fix_task)
        with open("static/json/metadata.json", "w", encoding="utf-8") as metadata_file:
            dump(reorganized, metadata_file, indent=4, ensure_ascii=False)


if __name__ == "__main__":
    main()
