from __future__ import annotations

import re
import json
import sys
from datetime import datetime
from pathlib import Path
from subprocess import PIPE, CalledProcessError, run
from typing import Any, Dict, Optional
from functools import lru_cache

import loguru
from rich import inspect as rinspect
from rich.box import ROUNDED
from rich.console import Console, Group
from rich.panel import Panel
from rich.progress import Progress, TaskID
from rich.table import Table
from rich.text import Text as RichText
from rich_gradient import Rule

if __package__ in (None, ""):
    PACKAGE_ROOT = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(PACKAGE_ROOT))
    from ludden_yt_dlp import get_console, get_logger, get_progress
else:
    from . import get_console, get_logger, get_progress


from snoop import snoop # type: ignore[import]
from cheap_repr import register_repr, normal_repr # type: ignore[import]

if __package__ in (None, ""):
    PACKAGE_ROOT = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(PACKAGE_ROOT))
    from ludden_yt_dlp import get_console, get_logger, get_progress
else:
    from . import get_console, get_logger, get_progress

_console: Console = get_console()
_progress: Progress = get_progress(console=_console)
log: loguru.Logger = get_logger(console=_console, progress=_progress)

# Path to your metadata JSON
CWD = Path(__file__).resolve().parents[2]
STATIC = CWD / "static"
JSON_DIR = STATIC / "json"
METADATA_FILE: Path = JSON_DIR / "metadata.json"

@snoop()
def get_metadata() -> Dict[str, Any]:
    """Get the file path for the metadata JSON."""

    log.debug(f'METADATA_FILE: "{METADATA_FILE}"')
    if not METADATA_FILE.exists():
        log.error(f"Metadata file does not exist at {METADATA_FILE}")
        raise FileNotFoundError(f"Metadata file does not exist at {METADATA_FILE}")

    # open and read the metadata file
    with open(METADATA_FILE, "r", encoding="utf-8") as metadata_file:
        metadata_str = metadata_file.read()
        # rinspect(metadata_str, title="Metadata String")
        metadata = json.loads(metadata_str)
        log.debug(f"Loaded metadata from {METADATA_FILE}")
        # _console.print(metadata)
    return metadata


METADATA = get_metadata()
REGEX = re.compile(r"Episode (\d+)")
S1_DIR: Path = Path(
    "/Users/maxludden/Movies/Apple TV/Media.localized/TV Shows/SAO Abridged/Season 1"
)
S2_DIR: Path = Path(
    "/Users/maxludden/Movies/Apple TV/Media.localized/TV Shows/SAO Abridged/Season 2"
)

# Command name or path for exiftool
EXIFTOOL: str = "exiftool"

@snoop()
def get_video_filepaths() ->  Dict[int, Path]:
    """Get the file paths for all episodes."""
    video_paths: Dict[int, Path] = {}
    SAO_DIR: Path = Path(
        "/Users/maxludden/Movies/Apple TV/Media.localized/TV Shows/SAO Abridged"
    )
    for path1 in SAO_DIR.iterdir():
        log.debug(f"Scanning path: {path1}")
        if not path1.is_dir():
            log.debug(f"Skipping non-directory: {path1}")
            continue
        log.debug(f"Scanning directory: {path1}")
        for file in path1.iterdir():
            if file.suffix.lower() == ".mp4":
                log.debug(f"Scanning file: {file}")

                file_stem = file.stem
                log.debug(f"Processing file: {file.name} (stem: {file_stem})")
                match = re.search(REGEX, file_stem)
                if not match:
                    log.warning(f"Could not extract episode number from {file.name}")
                    continue
                ep = int(match.group(1))
                video_paths[ep] = file
            continue
        continue
    log.info(f"Found {len(video_paths)} video files.")
    return video_paths


@snoop(watch=["ep", "vpaths"])
def extract_vid_metadata(
    ep: int,
    vpaths: Dict[int, Path],
) -> Dict[str, Any]:
    """Extract metadata from a video file using exiftool.
    Args:
        ep (int): Episode number to extract metadata for.
        vpaths (Dict[int, Path]): Dictionary of episode numbers to video file paths.
    Returns:
        Dict[str, Any]: Extracted metadata.
    """
    vid_filepath = vpaths[ep]
    log.debug(f"Extracting metadata from video file: {vid_filepath}")
    try:
        # Call exiftool and capture JSON output (no shell redirection)
        result = run(
            [EXIFTOOL, str(vid_filepath), "-json"],
            stdout=PIPE,
            stderr=PIPE,
            check=True,
            text=True,
        )

        if not result.stdout:
            raise ValueError("No output from exiftool command.")

        metadata = json.loads(result.stdout)

        if isinstance(metadata, list) and metadata:
            log.trace(
                f"Extracted list metadata from {vid_filepath}, extracting metadata[0]:{metadata[0]}"
            )
            return metadata[0]
        if isinstance(metadata, dict):
            log.trace(f"Extracted dict metadata from {vid_filepath}: {metadata}")
            return metadata

        # If we get here, the metadata format was unexpected
        raise RuntimeError(f"Unexpected metadata format from {vid_filepath}: {type(metadata)}")

    except CalledProcessError as e:
        log.error(f"exiftool command failed for {vid_filepath}: {e}")
        raise
    except json.JSONDecodeError as e:
        log.error(f"Failed to parse JSON from exiftool output for {vid_filepath}: {e}")
        raise RuntimeError(f"Failed to parse JSON from exiftool output for {vid_filepath}") from e
    except Exception as e:
        log.error(f"Error extracting metadata from {vid_filepath}: {e}")
        raise Exception(f"Error extracting metadata from {vid_filepath}") from e

def main() -> None:
    """Main function to extract and display metadata for all episodes."""
    VPATHS: Dict[int, Path] = dict(get_video_filepaths())
    for episode in sorted(VPATHS.keys()):
        meta = extract_vid_metadata(episode, VPATHS)
        # rinspect(meta, title=f"Metadata for Episode {episode:02d}")
        _console.print(

        )

if __name__ == "__main__":
    main()
