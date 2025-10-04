.PHONY: help run download clean

PYTHON ?= python3
MODULE := ludden_yt_dlp

# User-configurable knobs
PLAYLIST_URL ?=
OUT_DIR ?= Downloads
FORMAT ?= b[ext=mp4]+ba[ext=m4a]/b
ARCHIVE ?=
EXEC ?= yt-dlp_macos
BROWSER ?= Safari-26.0
BROWSER_PROFILE ?=
NO_BROWSER_COOKIES ?= 0
EXTRA_ARGS ?=

ifeq ($(strip $(PLAYLIST_URL)),)
required_url = $(error Set PLAYLIST_URL to the playlist you want to download.)
endif

ifeq ($(strip $(ARCHIVE)),)
archive_flag :=
else
archive_flag := --archive $(ARCHIVE)
endif

ifeq ($(strip $(NO_BROWSER_COOKIES)),0)
    browser_flags := --browser $(BROWSER)
    ifneq ($(strip $(BROWSER_PROFILE)),)
        browser_flags += --browser-profile $(BROWSER_PROFILE)
    endif
else
    browser_flags := --no-browser-cookies
endif

help:
	@$(PYTHON) - <<'PY'
from rich.console import Console, Group
from rich.table import Table
from rich.panel import Panel
from rich_gradient import Gradient
from rich_color_ext import install as rc_install

console = Console()
rc_install()

table = Table(title="ludden-yt-dlp Make targets", show_header=True, header_style="bold cyan")
table.add_column("Target", style="bold")
table.add_column("Description")
table.add_row("run", "Download playlist defined by PLAYLIST_URL")
table.add_row("download", "Alias for run")
table.add_row("clean", "Display clean-up message (placeholder)")

vars_table = Table(title="Configurable variables", show_header=True, header_style="bold magenta")
vars_table.add_column("Variable", style="bold")
vars_table.add_column("Default")
vars_table.add_column("Notes")
vars_table.add_row("PLAYLIST_URL", "(required)", "Set to the playlist you want to download")
vars_table.add_row("OUT_DIR", "$(OUT_DIR)", "Output directory")
vars_table.add_row("FORMAT", "$(FORMAT)", "yt-dlp format selector")
vars_table.add_row("ARCHIVE", "$(ARCHIVE)", "Download archive file path")
vars_table.add_row("EXEC", "$(EXEC)", "yt-dlp executable name or path")
vars_table.add_row("BROWSER", "$(BROWSER)", "Cookies browser backend")
vars_table.add_row("BROWSER_PROFILE", "$(BROWSER_PROFILE)", "Optional browser profile name")
vars_table.add_row("NO_BROWSER_COOKIES", "$(NO_BROWSER_COOKIES)", "Set to 1 to disable browser cookies")
vars_table.add_row("EXTRA_ARGS", "$(EXTRA_ARGS)", "Additional flags passed through to the script")

console.print(Gradient(Panel(Group(table, vars_table))))

console.print("Override defaults with: make TARGET VAR=value", style="dim")
PY

run download: ; $(required_url)
	$(PYTHON) -m $(MODULE) \
		--url "$(PLAYLIST_URL)" \
		--out "$(OUT_DIR)" \
		--format "$(FORMAT)" \
		--exe "$(EXEC)" \
		$(archive_flag) \
		$(browser_flags) \
		$(EXTRA_ARGS)

clean:
	@echo "No intermediate artifacts to clean."
