from __future__ import annotations
import json
from pathlib import Path

URLS = {
    1: "https://www.youtube.com/watch?v=V6kJKxvbgZ0",
    2: "https://www.youtube.com/watch?v=Ye2u1za7Pac",
    3: "https://www.youtube.com/watch?v=dhmGJrX3f48",
    4: "https://www.youtube.com/watch?v=Oh8AsXWcBbc",
    5: "https://www.youtube.com/watch?v=8bxDyZi21hY",
    6: "https://www.youtube.com/watch?v=PsWj_RKbkxU",
    7: "https://www.youtube.com/watch?v=Ak8cY6Cd63k",
    8: "https://www.youtube.com/watch?v=6TNF9YRTKlg",
    9: "https://www.youtube.com/watch?v=hWozHt9wbO4",
    10: "https://www.youtube.com/watch?v=nqD0zDwOvds",
    11: "https://www.youtube.com/watch?v=CIj49_mqcMs",
    12: "https://www.youtube.com/watch?v=ejoaGY6bkOs",
    13: "https://www.youtube.com/watch?v=c4kxn9ualhk",
    14: "https://www.youtube.com/watch?v=F7bzWoWNz1w",
    15: "https://www.youtube.com/watch?v=2wkvg_uWOc4",
    16: "https://www.youtube.com/watch?v=9gIXoaB-Jik",
    17: "https://www.youtube.com/watch?v=o0rma7Gxnk8",
    18: "https://www.youtube.com/watch?v=hSy_uru3JCI",
    19: "https://www.youtube.com/watch?v=Fgasjk_2lpc",
}

def patch_meta(meta_path: Path) -> None:
    """
    Add a 'url' field to each episode object in your meta.json where we have a URL.
    Leaves episode 13 untouched (unavailable).
    """
    data = json.loads(meta_path.read_text())
    for ep in data:
        overall = int(ep["overall"])
        url = URLS.get(overall)
        if url:
            ep["url"] = url
    meta_path.write_text(json.dumps(data, indent=2))

if __name__ == "__main__":
    path = Path("static/json/meta.json")
    patch_meta(path)
    print("Patched meta.json with url fields.")
