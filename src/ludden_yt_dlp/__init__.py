"""Rich console, progress, and logger setup for ludden_yt_dlp."""
from __future__ import annotations

from typing import Optional

import loguru
from loguru import logger
from rich.console import Console
from rich.logging import RichHandler
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.traceback import install as tr_install
from rich_color_ext import install as rc_install
from rich_gradient import Rule

__all__ = [
    "_console",
    "_progress",
    "get_console",
    "get_progress",
    "get_logger",
    "log",
]

rc_install()

_banner_shown = False  # pylint: disable=invalid-name
_logger_configured = False  # pylint: disable=invalid-name

def get_console(
    console: Optional[Console] = None,
    _banner_shown: bool = _banner_shown,
) -> Console:
    """Get a Rich Console instance.
    Args:
        console: Optional existing Console instance.
    Returns:
        A rich Console instance with traceback installed.
    """
    if console is None:
        console = Console()
        tr_install(console=console)
    if not _banner_shown:
        console.line()
        console.print(
            Rule("Debugging with Rich", align="left")
        )
        console.line()
        _banner_shown = True
    return console


def get_progress(
    progress: Optional[Progress] = None,
    console: Optional[Console] = None,
) -> Progress:
    """Get a Rich Progress instance.
    Args:
        progress: Optional existing Progress instance to reuse.
        console: Optional existing Console instance.
    Returns:
        A rich Progress instance with a spinner, bar, and time elapsed.
    """
    if progress is not None:
        return progress
    if console is None:
        console = get_console()
    return Progress(
        TextColumn("[progress.description]{task.description}"),
        SpinnerColumn("simpleDots"),
        BarColumn(bar_width=None),
        TimeElapsedColumn(),
        MofNCompleteColumn(),
        console=console,
    )


def get_logger(
    console: Optional[Console] = None,
    progress: Optional[Progress] = None,
    *,
    _logger_configured: bool = _logger_configured,
    force: bool = False,
) -> loguru.Logger:
    """Get a Loguru logger instance with RichHandler.
    Args:
        console: Optional existing Console instance.
        progress: Optional progress instance; its console is reused.
        force: Reconfigure the logger even if it was already set up.
    Returns:
        A Loguru logger instance with RichHandler.
    """
    # log.trace(f"Entered get_logger({console=}, {progress=}, {force=})...")
    target_console = progress.console if progress is not None else console
    if target_console is None:
        target_console = get_console()

    if _logger_configured:
        if not force:
            return logger
    logger.remove()
    logger.add(
        sink=RichHandler(
            level="INFO",
            console=target_console,
            rich_tracebacks=True,
            tracebacks_show_locals=True,
            markup=True,
        ),
        format="{message}",
        level="INFO",
        colorize=False,
        catch=True,
    )
    logger.add(
        sink="ludden_yt_dlp.log",
        format="{time:YYYY-MM-DD at HH:mm:ss} | {file.name} | {line} | {message}",
        level="TRACE",
        rotation="10 MB",
        retention="10 days",
        compression="zip",
        enqueue=True,
        catch=True,
        mode="w"
    )
    _logger_configured = True
    return logger


_console = get_console()
_progress = get_progress(console=_console)
log = get_logger(console=_console, progress=_progress)

if __name__ == "__main__":
    logger.info("This is a test log message.")
    with _progress:
        task = _progress.add_task("Setting up logging...", total=100)
        for i in range(100):
            _progress.advance(task)
            import time

            time.sleep(0.01)
    log.success("[b #0f0]Processing complete![/]")
