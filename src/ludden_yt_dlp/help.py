# pylint: disable=anomalous-backslash-in-string
"""Styled help output that mimics the Rich CLI look."""

from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich_color_ext import install as rc_install
from dataclasses import dataclass
from typing import Any, Dict

def build_usage_line() -> Panel:
    """Construct the usage line panel."""
    usage = Text("Usage: ", style="bold")
    usage.append("python -m ludden_yt_dlp ", style="cyan")
    usage.append("[OPTIONS] ", style="bold yellow")
    usage.append("--url <PLAYLIST_URL>", style="bright_magenta")
    return Panel(usage, border_style="cyan", padding=(0, 2), expand=False)

@dataclass
class Option:
    """Data class for CLI options."""
    option: str
    desc: str
    short: str = ""
    var: str = ""
    note: str = ""




OPTIONS: List[]
def build_options_table(options: Dict[str, Any]) -> Panel:
    """Construct the options table panel."""
    grid = Table.grid()
    grid.add_column(style="bold #20cb80", no_wrap=True)
    grid.add_column(style="bold #24aed4", no_wrap=True)
    grid.add_column(style="", no_wrap=True)

    grid.add_row(header_option, header_desc)
    grid.add_row("-u, --url URL", "YouTube playlist URL (required)")
    grid.add_row("-o, --out PATH", "Directory for downloads (default: downloads)")
    grid.add_row(
        "-f, --format FORMAT",
        "yt-dlp format selector, e.g. bestvideo+bestaudio/best",
    )
    grid.add_row(
        "-a, --archive PATH",
        "Download archive file to skip previously downloaded videos",
    )
    grid.add_row("--exe PATH", "Executable name or path (default: yt-dlp_macos)")
    grid.add_row(
        "--browser NAME",
        "Import cookies from browser (default: chrome)",
    )
    grid.add_row(
        "--browser-profile NAME",
        "Browser profile to pair with --browser",
    )
    grid.add_row(
        "--no-browser-cookies",
        "Disable cookie retrieval, even if a browser is configured",
    )
    grid.add_row("-h, --help", "Show argparse help and exit")

    return Panel(grid, title="Options", border_style="bright_black", expand=False)


def build_examples_panel() -> Panel:
    grid = Table.grid(padding=(0, 2))
    grid.add_column(style="bold green", no_wrap=True)
    grid.add_column()
    grid.add_row(
        "Example",
        Text(
            "python -m ludden_yt_dlp --url https://youtu.be/playlist --browser chrome",
            style="bright_white",
        ),
    )
    grid.add_row(
        "",
        Text(
            "python -m ludden_yt_dlp --url ... --out ~/Downloads --no-browser-cookies",
            style="bright_white",
        ),
    )
    return Panel(grid, title="Examples", border_style="bright_black", expand=False)


def main() -> None:
    rc_install()
    console = Console()

    title = Text("ludden-yt-dlp v0.1.0 😎", style="bold magenta")
    console.print(title, justify="center")

    subtitle = Text("Rich help for the local yt-dlp wrapper", style="dim")
    console.print(subtitle, justify="center")
    console.print()

    console.print(build_usage_line(), justify="center")
    console.print()
    console.print(build_options_table(), justify="center")
    console.print()
    console.print(build_examples_panel(), justify="center")
    console.print()
    console.print("Tip: combine with the Makefile for repeatable downloads.", style="dim", justify="center")


if __name__ == "__main__":
    main()
