from typing import List, Optional
from pydantic import BaseModel, Field
from rich.repr import RichReprResult, rich_repr

from cheap_repr import register_repr, normal_repr # type: ignore[import]


@rich_repr
class ExifMetadata(BaseModel):
    """Pydantic model for ExifTool-style metadata of a media file."""

    source_file: str = Field(..., alias="SourceFile")
    exif_tool_version: float = Field(..., alias="ExifToolVersion")
    file_name: str = Field(..., alias="FileName")
    directory: str = Field(..., alias="Directory")
    file_size: str = Field(..., alias="FileSize")
    file_modify_date: str = Field(..., alias="FileModifyDate")
    file_access_date: str = Field(..., alias="FileAccessDate")
    file_inode_change_date: str = Field(..., alias="FileInodeChangeDate")
    file_permissions: str = Field(..., alias="FilePermissions")
    file_type: str = Field(..., alias="FileType")
    file_type_extension: str = Field(..., alias="FileTypeExtension")
    mime_type: str = Field(..., alias="MIMEType")
    major_brand: Optional[str] = Field(None, alias="MajorBrand")
    minor_version: Optional[str] = Field(None, alias="MinorVersion")
    compatible_brands: List[str] = Field(default_factory=list, alias="CompatibleBrands")
    media_data_size: Optional[int] = Field(None, alias="MediaDataSize")
    media_data_offset: Optional[int] = Field(None, alias="MediaDataOffset")
    movie_header_version: Optional[int] = Field(None, alias="MovieHeaderVersion")
    create_date: Optional[str] = Field(None, alias="CreateDate")
    modify_date: Optional[str] = Field(None, alias="ModifyDate")
    time_scale: Optional[int] = Field(None, alias="TimeScale")
    duration: Optional[str] = Field(None, alias="Duration")
    preferred_rate: Optional[float] = Field(None, alias="PreferredRate")
    preferred_volume: Optional[str] = Field(None, alias="PreferredVolume")
    track_id: Optional[int] = Field(None, alias="TrackID")
    track_duration: Optional[str] = Field(None, alias="TrackDuration")
    audio_format: Optional[str] = Field(None, alias="AudioFormat")
    audio_channels: Optional[int] = Field(None, alias="AudioChannels")
    audio_bits_per_sample: Optional[int] = Field(None, alias="AudioBitsPerSample")
    audio_sample_rate: Optional[int] = Field(None, alias="AudioSampleRate")
    image_width: Optional[int] = Field(None, alias="ImageWidth")
    image_height: Optional[int] = Field(None, alias="ImageHeight")
    video_frame_rate: Optional[float] = Field(None, alias="VideoFrameRate")
    pixel_aspect_ratio: Optional[str] = Field(None, alias="PixelAspectRatio")
    title: Optional[str] = Field(None, alias="Title")
    genre: Optional[str] = Field(None, alias="Genre")
    description: Optional[str] = Field(None, alias="Description")
    tv_show: Optional[str] = Field(None, alias="TVShow")
    tv_network_name: Optional[str] = Field(None, alias="TVNetworkName")
    tv_episode_id: Optional[int] = Field(None, alias="TVEpisodeID")
    tv_season: Optional[int] = Field(None, alias="TVSeason")
    tv_episode: Optional[int] = Field(None, alias="TVEpisode")
    cast: List[str] = Field(default_factory=list, alias="Cast")
    encoder: Optional[str] = Field(None, alias="Encoder")
    media_type: Optional[str] = Field(None, alias="MediaType")
    content_rating: Optional[str] = Field(None, alias="ContentRating")
    avg_bitrate: Optional[str] = Field(None, alias="AvgBitrate")
    rotation: Optional[int] = Field(None, alias="Rotation")

    class Config:
        """Pydantic configuration for ExifMetadata model."""
        populate_by_name = True
        validate_by_name = True
        json_schema_extra = {"example": {
            "SourceFile": "/Users/maxludden/Downloads/SAO Abridged/Episode 07.mp4",
            "ExifToolVersion": 13.38,
            "FileName": "Episode 07.mp4",
            "Directory": "/Users/maxludden/Downloads/SAO Abridged",
            "FileSize": "122 MB",
            "MIMEType": "video/mp4",
            "Title": "Episode 7",
            "TVShow": "SAO Abridged",
            "Cast": ["Mackenzie Murdock", "Carrie Johnston"],
        }}


register_repr(ExifMetadata)(normal_repr)
