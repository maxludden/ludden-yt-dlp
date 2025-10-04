#!/usr/bin/env python3
"""
Download a YouTube playlist using a local `yt-dlp_macos` executable.

Usage:
    python -m ludden_yt_dlp --url PLAYLIST_URL \
        [--out DIR] [--format FORMAT] [--archive ARCHIVE] \
        [--browser BROWSER] [--browser-profile PROFILE] [--no-browser-cookies]
"""

import argparse
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

from ludden_yt_dlp import console

DEFAULT_EXECUTABLE_NAME = "yt-dlp_macos"
DEFAULT_EXECUTABLE_PATH = Path(
    "/Users/maxludden/dev/py/ludden-yt-dlp/yt-dlp_macos"
)


def find_executable(name: str = DEFAULT_EXECUTABLE_NAME) -> Path:
    """Find the executable in the same directory as this script or in PATH.
    Args:
        name: Name of the executable to find.
    Returns:
        Path to the executable.
    Raises:
        FileNotFoundError: If the executable is not found.
    """
    # Check same directory as this script first, then PATH
    here = Path(__file__).resolve().parent
    local = here / name
    if local.exists() and local.is_file() and os_access_executable(local):
        return local

    # Check default path next
    elif DEFAULT_EXECUTABLE_PATH.exists() and os_access_executable(
        DEFAULT_EXECUTABLE_PATH
    ):
        return DEFAULT_EXECUTABLE_PATH

    # Finally, check in PATH
    which = shutil.which(name)
    if which:
        return Path(which)
    raise FileNotFoundError(
        f"Could not find executable '{name}' in script dir or PATH."
    )


def os_access_executable(path: Path) -> bool:
    """Check if the path is an executable file using os.access.
    Args:
        path: Path to the file to check.
    Returns:
        True if the file is executable, False otherwise.
    """
    from os import access, X_OK  # delayed import to avoid top-level os import
    try:
        return path.exists() and path.is_file() and access(str(path), X_OK)
    except Exception:
        console.log(f"Error checking if {path} is executable")
        return False


def build_command(

    playlist_url: str,
    exe: Path = DEFAULT_EXECUTABLE_PATH,
    out_dir: Path = Path.home() / "Downloads",
    fmt: str,
    archive: Path | None,
    browser: str | None,
    browser_profile: str | None,
) -> list[str]:
    """Build the yt-dlp command to download the playlist.
    Args:
        playlist_url: URL of the YouTube playlist.
        exe: Path to the yt-dlp executable.
        out_dir: Directory to save downloads.
        fmt: yt-dlp format selector.
        archive: Optional path to download archive file.
    Returns:
        List of command arguments.
    """
    out_template = str(
        out_dir / "%(playlist_title)s" / "%(playlist_index)s - %(title)s.%(ext)s"
    )
    cmd = [
        str(exe),
        playlist_url,
        "--yes-playlist",
        "-o",
        out_template,
        "-f",
        fmt,
        "--ignore-errors",
        "--no-overwrites",
        "--continue",
    ]
    if archive:
        cmd += ["--download-archive", str(archive)]
    if browser:
        browser_arg = browser
        if browser_profile:
            browser_arg = f"{browser},{browser_profile}"
        cmd += ["--cookies-from-browser", browser_arg]
    return cmd


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Download a YouTube playlist using yt-dlp_macos"
    )
    parser.add_argument("--url", "-u", required=True, help="YouTube playlist URL")
    parser.add_argument("--out", "-o", default="downloads", help="Output directory")
    parser.add_argument(
        "--format",
        "-f",
        default="best",
        help="yt-dlp format selector, e.g. 'bestvideo+bestaudio/best'",
    )
    parser.add_argument(
        "--archive",
        "-a",
        default=None,
        help="Path to download archive file to avoid re-downloading",
    )
    parser.add_argument(
        "--exe",
        default=DEFAULT_EXECUTABLE_NAME,
        help="Executable name or path (default: yt-dlp_macos)",
    )
    parser.add_argument(
        "--browser",
        default="chrome",
        help="Pass cookies from browser via yt-dlp (default: chrome)",
    )
    parser.add_argument(
        "--browser-profile",
        default=None,
        help="Optional browser profile name when using --browser",
    )
    parser.add_argument(
        "--no-browser-cookies",
        action="store_true",
        help="Disable browser cookie retrieval even if --browser is set",
    )
    args = parser.parse_args()

    try:
        exe_path = find_executable(args.exe)
    except FileNotFoundError as e:
        print(e, file=sys.stderr)
        sys.exit(2)

    out_dir = Path(args.out).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    archive_path = Path(args.archive).expanduser().resolve() if args.archive else None
    browser = None if args.no_browser_cookies else args.browser

    cmd = build_command(
        exe_path,
        args.url,
        out_dir,
        args.format,
        archive_path,
        browser,
        args.browser_profile,
    )
    print("Running:", shlex.join(cmd))
    try:
        # Let yt-dlp print progress to the terminal
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"yt-dlp exited with code {e.returncode}", file=sys.stderr)
        sys.exit(e.returncode)


if __name__ == "__main__":
    main()
