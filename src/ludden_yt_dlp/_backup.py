from __future__ import annotations

import sys
from dataclasses import dataclass, field
from datetime import datetime
from json import dump, dumps, load, loads
from pathlib import Path
from shutil import copyfile
from subprocess import PIPE, CalledProcessError, run
from typing import Any, Dict, List, Optional, Tuple

import loguru
from rich.console import Console
from rich.progress import Progress, TaskID
from rich.table import Table
from rich.text import Text as RichText

if __package__ in (None, ""):
    PACKAGE_ROOT = Path(__file__).resolve().parent.parent
    sys.path.insert(0, str(PACKAGE_ROOT))
    from ludden_yt_dlp import get_console, get_logger, get_progress
else:
    from . import get_console, get_logger, get_progress

_console: Console = get_console()
_progress: Progress = get_progress(console=_console)
log: loguru.Logger = get_logger(console=_console, progress=_progress)


@dataclass(slots=True)
class EpisodeMetadata:
    """Typed representation of the episode metadata JSON payload."""

    source_file: str
    exif_tool_version: float
    file_name: str
    directory: str
    file_size: str
    file_modify_date: str
    file_access_date: str
    file_inode_change_date: str
    file_permissions: str
    file_type: str
    file_type_extension: str
    mime_type: str
    major_brand: str
    minor_version: str
    compatible_brands: List[str] = field(default_factory=list)
    media_data_size: Optional[int] = None
    media_data_offset: Optional[int] = None
    movie_header_version: Optional[int] = None
    create_date: Optional[str] = None
    modify_date: Optional[str] = None
    time_scale: Optional[int] = None
    duration: Optional[str] = None
    preferred_rate: Optional[int] = None
    preferred_volume: Optional[str] = None
    preview_time: Optional[str] = None
    preview_duration: Optional[str] = None
    poster_time: Optional[str] = None
    selection_time: Optional[str] = None
    selection_duration: Optional[str] = None
    current_time: Optional[str] = None
    next_track_id: Optional[int] = None
    track_header_version: Optional[int] = None
    track_create_date: Optional[str] = None
    track_modify_date: Optional[str] = None
    track_id: Optional[int] = None
    track_duration: Optional[str] = None
    track_layer: Optional[int] = None
    track_volume: Optional[str] = None
    balance: Optional[int] = None
    audio_format: Optional[str] = None
    audio_channels: Optional[int] = None
    audio_bits_per_sample: Optional[int] = None
    audio_sample_rate: Optional[int] = None
    buffer_size: Optional[int] = None
    max_bitrate: Optional[int] = None
    average_bitrate: Optional[int] = None
    subtitle_track: Optional[int] = None
    image_width: Optional[int] = None
    image_height: Optional[int] = None
    graphics_mode: Optional[str] = None
    op_color: Optional[str] = None
    compressor_id: Optional[str] = None
    source_image_width: Optional[int] = None
    source_image_height: Optional[int] = None
    x_resolution: Optional[int] = None
    y_resolution: Optional[int] = None
    bit_depth: Optional[int] = None
    color_profiles: Optional[str] = None
    color_primaries: Optional[str] = None
    transfer_characteristics: Optional[str] = None
    matrix_coefficients: Optional[str] = None
    video_full_range_flag: Optional[str] = None
    pixel_aspect_ratio: Optional[str] = None
    video_frame_rate: Optional[float] = None
    extended_language_tag: Optional[str] = None
    matrix_structure: Optional[str] = None
    media_header_version: Optional[int] = None
    media_create_date: Optional[str] = None
    media_modify_date: Optional[str] = None
    media_time_scale: Optional[int] = None
    media_duration: Optional[str] = None
    media_language_code: Optional[str] = None
    warning: Optional[str] = None
    handler_description: Optional[str] = None
    other_format: Optional[str] = None
    font_table: Optional[str] = None
    forced_subtitle_track: Optional[int] = None
    handler_type: Optional[str] = None
    handler_vendor_id: Optional[str] = None
    title: Optional[str] = None
    genre: Optional[str] = None
    content_create_date: Optional[str] = None
    tv_show: Optional[str] = None
    tv_network_name: Optional[str] = None
    tv_episode_id: Optional[int] = None
    tv_season: Optional[int] = None
    tv_episode: Optional[int] = None
    description: Optional[str] = None
    encoder: Optional[str] = None
    hd_video: Optional[str] = None
    media_type: Optional[str] = None
    cover_art: Optional[str] = None
    content_rating: Optional[str] = None
    cast: List[str] = field(default_factory=list)
    image_size: Optional[str] = None
    megapixels: Optional[float] = None
    rotation: Optional[int] = None

    @classmethod
    def from_raw(cls, payload: Dict[str, Any]) -> "EpisodeMetadata":
        """Build an ``EpisodeMetadata`` from the raw ExifTool payload."""

        return cls(
            source_file=payload.get("SourceFile", ""),
            exif_tool_version=float(payload.get("ExifToolVersion", 0.0)),
            file_name=payload.get("FileName", ""),
            directory=payload.get("Directory", ""),
            file_size=payload.get("FileSize", ""),
            file_modify_date=payload.get("FileModifyDate", ""),
            file_access_date=payload.get("FileAccessDate", ""),
            file_inode_change_date=payload.get("FileInodeChangeDate", ""),
            file_permissions=payload.get("FilePermissions", ""),
            file_type=payload.get("FileType", ""),
            file_type_extension=payload.get("FileTypeExtension", ""),
            mime_type=payload.get("MIMEType", ""),
            major_brand=payload.get("MajorBrand", ""),
            minor_version=str(payload.get("MinorVersion", "")),
            compatible_brands=list(payload.get("CompatibleBrands", [])),
            media_data_size=payload.get("MediaDataSize"),
            media_data_offset=payload.get("MediaDataOffset"),
            movie_header_version=payload.get("MovieHeaderVersion"),
            create_date=payload.get("CreateDate"),
            modify_date=payload.get("ModifyDate"),
            time_scale=payload.get("TimeScale"),
            duration=payload.get("Duration"),
            preferred_rate=payload.get("PreferredRate"),
            preferred_volume=str(payload.get("PreferredVolume"))
            if payload.get("PreferredVolume") is not None
            else None,
            preview_time=payload.get("PreviewTime"),
            preview_duration=payload.get("PreviewDuration"),
            poster_time=payload.get("PosterTime"),
            selection_time=payload.get("SelectionTime"),
            selection_duration=payload.get("SelectionDuration"),
            current_time=payload.get("CurrentTime"),
            next_track_id=payload.get("NextTrackID"),
            track_header_version=payload.get("TrackHeaderVersion"),
            track_create_date=payload.get("TrackCreateDate"),
            track_modify_date=payload.get("TrackModifyDate"),
            track_id=payload.get("TrackID"),
            track_duration=payload.get("TrackDuration"),
            track_layer=payload.get("TrackLayer"),
            track_volume=str(payload.get("TrackVolume"))
            if payload.get("TrackVolume") is not None
            else None,
            balance=payload.get("Balance"),
            audio_format=payload.get("AudioFormat"),
            audio_channels=payload.get("AudioChannels"),
            audio_bits_per_sample=payload.get("AudioBitsPerSample"),
            audio_sample_rate=payload.get("AudioSampleRate"),
            buffer_size=payload.get("BufferSize"),
            max_bitrate=payload.get("MaxBitrate"),
            average_bitrate=payload.get("AverageBitrate"),
            subtitle_track=payload.get("SubtitleTrack"),
            image_width=payload.get("ImageWidth"),
            image_height=payload.get("ImageHeight"),
            graphics_mode=payload.get("GraphicsMode"),
            op_color=payload.get("OpColor"),
            compressor_id=payload.get("CompressorID"),
            source_image_width=payload.get("SourceImageWidth"),
            source_image_height=payload.get("SourceImageHeight"),
            x_resolution=payload.get("XResolution"),
            y_resolution=payload.get("YResolution"),
            bit_depth=payload.get("BitDepth"),
            color_profiles=payload.get("ColorProfiles"),
            color_primaries=payload.get("ColorPrimaries"),
            transfer_characteristics=payload.get("TransferCharacteristics"),
            matrix_coefficients=payload.get("MatrixCoefficients"),
            video_full_range_flag=payload.get("VideoFullRangeFlag"),
            pixel_aspect_ratio=payload.get("PixelAspectRatio"),
            video_frame_rate=float(payload.get("VideoFrameRate"))
            if payload.get("VideoFrameRate") is not None
            else None,
            extended_language_tag=payload.get("ExtendedLanguageTag"),
            matrix_structure=payload.get("MatrixStructure"),
            media_header_version=payload.get("MediaHeaderVersion"),
            media_create_date=payload.get("MediaCreateDate"),
            media_modify_date=payload.get("MediaModifyDate"),
            media_time_scale=payload.get("MediaTimeScale"),
            media_duration=payload.get("MediaDuration"),
            media_language_code=payload.get("MediaLanguageCode"),
            warning=payload.get("Warning"),
            handler_description=payload.get("HandlerDescription"),
            other_format=payload.get("OtherFormat"),
            font_table=payload.get("FontTable"),
            forced_subtitle_track=payload.get("ForcedSubtitleTrack"),
            handler_type=payload.get("HandlerType"),
            handler_vendor_id=payload.get("HandlerVendorID"),
            title=payload.get("Title"),
            genre=payload.get("Genre"),
            content_create_date=payload.get("ContentCreateDate"),
            tv_show=payload.get("TVShow"),
            tv_network_name=payload.get("TVNetworkName"),
            tv_episode_id=payload.get("TVEpisodeID"),
            tv_season=payload.get("TVSeason"),
            tv_episode=payload.get("TVEpisode"),
            description=payload.get("Description"),
            encoder=payload.get("Encoder"),
            hd_video=payload.get("HDVideo"),
            media_type=payload.get("MediaType"),
            cover_art=payload.get("CoverArt"),
            content_rating=payload.get("ContentRating"),
            cast=list(payload.get("Cast", [])),
            image_size=payload.get("ImageSize"),
            megapixels=float(payload.get("Megapixels"))
            if payload.get("Megapixels") is not None
            else None,
            rotation=payload.get("Rotation"),
        )

    def to_raw(self) -> Dict[str, Any]:
        """Return a dictionary shaped like the original metadata JSON."""

        data: Dict[str, Any] = {
            "SourceFile": self.source_file,
            "ExifToolVersion": self.exif_tool_version,
            "FileName": self.file_name,
            "Directory": self.directory,
            "FileSize": self.file_size,
            "FileModifyDate": self.file_modify_date,
            "FileAccessDate": self.file_access_date,
            "FileInodeChangeDate": self.file_inode_change_date,
            "FilePermissions": self.file_permissions,
            "FileType": self.file_type,
            "FileTypeExtension": self.file_type_extension,
            "MIMEType": self.mime_type,
            "MajorBrand": self.major_brand,
            "MinorVersion": self.minor_version,
            "CompatibleBrands": self.compatible_brands,
        }

        optional_mapping: Dict[str, Any] = {
            "MediaDataSize": self.media_data_size,
            "MediaDataOffset": self.media_data_offset,
            "MovieHeaderVersion": self.movie_header_version,
            "CreateDate": self.create_date,
            "ModifyDate": self.modify_date,
            "TimeScale": self.time_scale,
            "Duration": self.duration,
            "PreferredRate": self.preferred_rate,
            "PreferredVolume": self.preferred_volume,
            "PreviewTime": self.preview_time,
            "PreviewDuration": self.preview_duration,
            "PosterTime": self.poster_time,
            "SelectionTime": self.selection_time,
            "SelectionDuration": self.selection_duration,
            "CurrentTime": self.current_time,
            "NextTrackID": self.next_track_id,
            "TrackHeaderVersion": self.track_header_version,
            "TrackCreateDate": self.track_create_date,
            "TrackModifyDate": self.track_modify_date,
            "TrackID": self.track_id,
            "TrackDuration": self.track_duration,
            "TrackLayer": self.track_layer,
            "TrackVolume": self.track_volume,
            "Balance": self.balance,
            "AudioFormat": self.audio_format,
            "AudioChannels": self.audio_channels,
            "AudioBitsPerSample": self.audio_bits_per_sample,
            "AudioSampleRate": self.audio_sample_rate,
            "BufferSize": self.buffer_size,
            "MaxBitrate": self.max_bitrate,
            "AverageBitrate": self.average_bitrate,
            "SubtitleTrack": self.subtitle_track,
            "ImageWidth": self.image_width,
            "ImageHeight": self.image_height,
            "GraphicsMode": self.graphics_mode,
            "OpColor": self.op_color,
            "CompressorID": self.compressor_id,
            "SourceImageWidth": self.source_image_width,
            "SourceImageHeight": self.source_image_height,
            "XResolution": self.x_resolution,
            "YResolution": self.y_resolution,
            "BitDepth": self.bit_depth,
            "ColorProfiles": self.color_profiles,
            "ColorPrimaries": self.color_primaries,
            "TransferCharacteristics": self.transfer_characteristics,
            "MatrixCoefficients": self.matrix_coefficients,
            "VideoFullRangeFlag": self.video_full_range_flag,
            "PixelAspectRatio": self.pixel_aspect_ratio,
            "VideoFrameRate": self.video_frame_rate,
            "ExtendedLanguageTag": self.extended_language_tag,
            "MatrixStructure": self.matrix_structure,
            "MediaHeaderVersion": self.media_header_version,
            "MediaCreateDate": self.media_create_date,
            "MediaModifyDate": self.media_modify_date,
            "MediaTimeScale": self.media_time_scale,
            "MediaDuration": self.media_duration,
            "MediaLanguageCode": self.media_language_code,
            "Warning": self.warning,
            "HandlerDescription": self.handler_description,
            "OtherFormat": self.other_format,
            "FontTable": self.font_table,
            "ForcedSubtitleTrack": self.forced_subtitle_track,
            "HandlerType": self.handler_type,
            "HandlerVendorID": self.handler_vendor_id,
            "Title": self.title,
            "Genre": self.genre,
            "ContentCreateDate": self.content_create_date,
            "TVShow": self.tv_show,
            "TVNetworkName": self.tv_network_name,
            "TVEpisodeID": self.tv_episode_id,
            "TVSeason": self.tv_season,
            "TVEpisode": self.tv_episode,
            "Description": self.description,
            "Encoder": self.encoder,
            "HDVideo": self.hd_video,
            "MediaType": self.media_type,
            "CoverArt": self.cover_art,
            "ContentRating": self.content_rating,
            "Cast": self.cast,
            "ImageSize": self.image_size,
            "Megapixels": self.megapixels,
            "Rotation": self.rotation,
        }

        for key, value in optional_mapping.items():
            if value is not None and value != []:
                data[key] = value

        return data


# Path to your metadata JSON
CWD = Path(__file__).resolve().parents[2]
log.debug(f"CWD: \"{CWD}\"")
STATIC = CWD / "static"
log.debug(f"STATIC: \"{STATIC}\"")
JSON_DIR = STATIC / "json"
log.debug(f"JSON_DIR: \"{JSON_DIR}\"")
METADATA_FILE = Path("/Users/maxludden/dev/py/ludden-yt-dlp/static/json/metadata.json")
log.log("DEBUG", f"METADATA_FILE: \"{METADATA_FILE}\"")
BACKUP_DIR = JSON_DIR / "backups"
log.debug(f"BACKUP_DIR: \"{BACKUP_DIR}\"")
METADATA_JSON = BACKUP_DIR / "metadata.json"
log.debug(f"METADATA_JSON: \"{METADATA_JSON}\"")
TV_SHOWS_DIR: Path = (
    Path.home() / "Movies" / "Apple TV" / "Media.localized" / "TV Shows"
)
SAO_DIR: Path = TV_SHOWS_DIR / "SAO Abridged"
SEASON1_DIR: Path = SAO_DIR / "Season 1"
SEASON2_DIR: Path = SAO_DIR / "Season 2"
# (Optional) path to exiftool binary if not in PATH
EXIFTOOL = "exiftool"  # or e.g. "/usr/local/bin/exiftool"

if not BACKUP_DIR.exists():
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    log.info(f"Created backup directory at {BACKUP_DIR}")

def get_video_filepath(ep: int) -> Path:
    """Get the file path for a given episode number."""
    log.debug(f"Getting video filepath for episode {ep}...")
    match ep:
        case _ if ep < 12:
            return SEASON1_DIR / f"Episode {ep:02d}.mp4"
        case _ if 12 <= ep < 20:
            return SEASON2_DIR / f"Episode {ep:02d}.mp4"
        case _:
            raise ValueError("Episode must be between 1 and 24.")


def get_json_filepath(ep: int) -> Path:
    """Get the JSON metadata file path for a given episode number."""
    log.debug(f"BACKUP_DIR: `{BACKUP_DIR}`")
    filepath: Path =  BACKUP_DIR / f"Episode {ep:02d}.json"
    log.info(f"JSON filepath for episode {ep}: `{filepath}`")
    return filepath

def extract_metadata(ep: int) -> EpisodeMetadata:
    """Extract metadata from a video file using exiftool.
    Args:
        ep (int): Episode number to extract metadata for.
    Returns:
        Dict[str, Any]: A dictionary containing the extracted metadata.
    """
    log.trace(f"Entered extract_metadata({ep=})...")
    video_filepath = get_video_filepath(ep)
    log.debug(f"Extracting metadata from video file: {video_filepath}...")
    metadata_filepath = get_json_filepath(ep)
    log.debug(f"Corresponding metadata JSON file: {metadata_filepath}...")
    if metadata_filepath is not None and metadata_filepath.exists():
        log.debug(f"Removing existing metadata file: {metadata_filepath}...")
        metadata_filepath.unlink()

    try:
        # Run exiftool to extract metadata as JSON
        result = run(
            [EXIFTOOL, f"{video_filepath}", "-json", ">", f"{metadata_filepath}"],
            stdout=PIPE,
            stderr=PIPE,
            check=True,
            text=True,
        )
        if not result.stdout:
            raise ValueError("No output from exiftool command.")
        metadata = loads(result.stdout)
        if metadata:
            if isinstance(metadata, list):
                log.trace(
                    f"Extracted list metadata from {video_filepath}, extracting \
metadata[0]:{metadata[0]}"
                )
                return EpisodeMetadata.from_raw(metadata[0])
            if isinstance(metadata, dict):
                log.trace(f"Extracted dict metadata from {video_filepath}: {metadata}")
                return EpisodeMetadata.from_raw(metadata)

            _progress.console.log(
                f"[b #a00]`extract_metadata({video_filepath})`[/] [i #f00]returned \
unexpected type[/]"
            )
            raise ValueError(f"Unexpected metadata type: {type(metadata)}")
        raise ValueError(f"No metadata extracted from {video_filepath}")

    except (CalledProcessError, ValueError) as e:
        msg = RichText.from_markup(
            f"[b #a00]Failed to extract metadata from[/] []{video_filepath}[/]: {e}"
        )
        log.error(msg)
        raise ValueError(msg.plain) from e


def make_backup() -> None:
    """Create a backup of the existing metadata JSON file."""
    log.info("Entered make_backup()...")
    if not METADATA_FILE.exists():
        log.critical(f"No existing metadata file found at {METADATA_FILE}, skipping backup.")
        raise FileNotFoundError(f"No metadata file found at {METADATA_FILE}")

    log.success(f"Found existing metadata file at {METADATA_FILE}, proceeding with backup.")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = Path.cwd() / "json" / f"metadata_backup_{timestamp}.json"
    metadata: Dict[str, EpisodeMetadata] = {}
    with _progress:
        backup = _progress.add_task("Backing up metadata...", total=19)
        for ep in range(1, 20):
            log.trace(f"Processing Episode {ep}...")

            video_filepath = get_video_filepath(ep)
            log.debug(f"Video file path: {video_filepath}")

            json_filepath = get_json_filepath(ep)
            log.debug(f"Metadata JSON file path: {json_filepath}")

            if video_filepath.exists() and json_filepath.exists():
                log.trace(
                    f"Both video and JSON files exist for Episode {ep}, extracting metadata...")
                try:
                    log.info(
                        f"Processing Episode {ep}: {video_filepath} \
and {json_filepath}..."
                    )
                    ep_meta = extract_metadata(ep)
                    log.success(f"Episode {ep} metadata extracted successfully.")
                    json_filepath.open("w").write(dumps(ep_meta.to_raw(), indent=4))
                    log.info(f"Wrote metadata to {json_filepath}")
                    metadata[str(ep)] = ep_meta
                    _progress.update(backup, advance=1)
                    continue
                except Exception as e:
                    if not video_filepath.exists():
                        log.error(
                            f"Video file for Episode {ep} does not exist: {video_filepath}"
                        )
                    if not json_filepath.exists():
                        log.error(
                            f"Metadata JSON file for Episode {ep} does not exist: {json_filepath}"
                        )
                    raise FileNotFoundError(
                        f"Error processing Episode {ep}: {e}"
                    ) from e

        if len(metadata) != 19:
            log.error(
                f"Expected metadata for 19 episodes, but got {len(metadata)}. Aborting backup."
            )
        else:
            # Write the consolidated metadata to the main metadata file
            BACKUP_JSON = BACKUP_DIR / "backup.json"
            with BACKUP_JSON.open("w") as f:
                dump({key: value.to_raw() for key, value in metadata.items()}, f, indent=4)
            log.success(f"Created backup of metadata file: {backup_filename}")

if __name__ == "__main__":
    make_backup()
