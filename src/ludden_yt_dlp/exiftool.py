from __future__ import annotations

import json
import shlex
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass

import loguru

from rich import inspect
from rich.console import Console
from rich.progress import Progress

from ludden_yt_dlp import get_console, get_progress, get_logger

_console: Console = get_console()
_progress: Progress = get_progress(console=_console)
log: loguru.Logger = get_logger(console=_console, progress=_progress)

# Path to your metadata JSON
CWD = Path(__file__).parent.parent
STATIC = CWD / "static"
JSON_DIR = STATIC / "json"
META_JSON = JSON_DIR / "meta.json"
METADATA_JSON = JSON_DIR / "metadata.json"
# Directory containing your SAO Abridged files
VIDEO_ROOT = Path("/Users/maxludden/Downloads/SAO Abridged")
# (Optional) path to exiftool binary if not in PATH
EXIFTOOL = "exiftool"  # or e.g. "/usr/local/bin/exiftool"



@dataclass
class EpMeta:
    """Type alias for episode metadata dictionary."""
    overall: int
    season: int
    season_episode: int
    title: str
    written_by: str
    original_release_date: str
    description: str
    url: str

    @property
    def sourcefile(self) -> str:
        """Get the SourceFile path."""
        return self.gen_sourcefile()

    def gen_sourcefile(self) -> str:
        """Generate a SourceFile path based on overall episode number."""
        log.trace(f"Generating SourceFile for episode {self.overall}")
        stem: str = f"Episode {self.overall:02d}.mp4"
        path: Path = VIDEO_ROOT / stem
        log.debug(f"[dim italic]Generated SourceFile path:[/] {path}")
        return str(path)

    def get_meta_dict(self) -> Dict[str, Any]:
        """Return metadata as a dictionary."""
        cmd = [
            "exiftool",
            f"{self.sourcefile}",
            "-json",
            ">",
            f"static/json/exif-ep{self.overall:02d}.json"
        ]
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        if result.returncode != 0:
            log.error(f"Error getting metadata for episode {self.overall}: {result.stderr}")
            return {}
        return json.loads(result.stdout)

    def update_meta(self, new_meta: EpMeta) -> Dict[str, Any]:



def load_meta_index(json_path: Path = META_JSON) -> Dict[str, Dict[str, Any]]:
    """
    Load meta.json and return an index mapping a key (season_episode or filename)
    to the metadata dict.
    """
    with json_path.open("r", encoding="utf-8") as f:
        meta = json.load(f)
    index: Dict[str, Dict[str, Any]] = {}
    for episode in meta[0]:

        # Key strategy: season_episode (as int) or filename.
        # Here I'll use f"S{season:02d}E{season_episode:02d}" as a key
        episode_number: int = episode.get("overall")
        season_number: int = episode.get("season")
        season_episode: int = episode.get("season_episode")
        title: str = episode.get("title")
        written_by: str = episode.get("written_by")
        original_release_date_str: str = episode.get("original_release_date")
        description: str = episode.get("description")
        url: str = episode.get("url")
        ep = EpMeta(
            overall=episode_number,
            season=season_number,
            season_episode=season_episode,
            title=title,
            written_by=written_by,
            original_release_date=original_release_date_str,
            description=description,
            url=url,
        )

        index[key] = episode
    return index


def find_video_files(root: Path = Path.home() / "Downloads" / "SAO Abridged") -> list[Path]:
    """Recursively find .mp4 files under root."""
    return list(root.rglob("*.mp4"))


def build_exiftool_args(meta: Dict[str, Any]) -> list[str]:
    """
    Given your metadata dict for one episode, build a list of exiftool arguments
    to set tags. For example: ["-Title=…", "-Description=…", "-TVSeason=…", "-TVEpisode=…", "..."]
    """
    args: list[str] = []
    # mapping from your meta.json fields to the ExifTool tag names
    # You may tweak this mapping to match what ExifTool expects / what TV.app reads
    tag_map = {
        "title": "Title",
        "description": "Description",
        "season": "TVSeason",
        "season_episode": "TVEpisode",
        "url": "Comment",
        "original_release_date": "ContentCreateDate",
        "written_by": "Writer",

    }
    for k, v in meta.items():
        if v is None:
            continue
        if k in tag_map:
            exif_tag = tag_map[k]
            # convert v to string; escape as needed
            args.append(f"-{exif_tag}={v}")
    return args


def update_file_tags(video_path: Path, meta: Dict[str, Any]) -> bool:
    """
    Run exiftool on a single video file to set the tags from meta.
    Returns True if successful, False otherwise.
    """
    args = build_exiftool_args(meta)
    if not args:
        logger.warning(f"No matching tags to write for {video_path}")
        return False

    # use -overwrite_original to avoid creating backup .mp4_original etc.
    cmd = [EXIFTOOL] + args + ["-overwrite_original", str(video_path)]
    logger.debug(f"Running: {' '.join(shlex.quote(a) for a in cmd)}")
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        logger.success(f"Updated tags for ")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to update {video_path}: {e.stderr}")
        return False


def episode_key_from_filename(fn: str) -> Optional[str]:
    """
    Derive your key (e.g. "S01E07") from a filename string.
    You might parse patterns like "Episode 07.mp4", or look for SxxExx in name.
    Adjust this logic to match your filenames.
    """
    base = Path(fn).stem
    # naive: look for two digits at end
    import re

    m = re.search(r"Episode\s*(\d+)", base, re.IGNORECASE)
    if m:
        epnum = int(m.group(1))
        # if you know season 1 for all in that folder, you could assume season = 1
        return f"S01E{epnum:02d}"
    # fallback None
    return None


def main():
    logger.info("Loading meta index")
    meta_json = load_meta_index(META_JSON)
    video_files = find_video_files(VIDEO_ROOT)
    logger.info(f"Found {len(video_files)} video files")

    n_success = 0
    n_fail = 0
    for vp in video_files:
        key = episode_key_from_filename(vp.name)
        if key and key in meta_idx:
            meta = meta_idx[key]
            if update_file_tags(vp, meta):
                n_success += 1
            else:
                n_fail += 1
        else:
            logger.warning(f"No metadata entry for file {vp.name} (key={key})")

    logger.info(f"Completed. Success: {n_success}, Failures: {n_fail}")


if __name__ == "__main__":
    main()
