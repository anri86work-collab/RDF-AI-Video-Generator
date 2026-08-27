"""
Pipeline Model - Definisi pipeline untuk berbagai jenis video generation.

Pipeline adalah alur kerja spesifik:
- Text → Video
- Image → Video
- Video → Video (Merge/Combine)
- Media → Composite
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any
from enum import Enum


class PipelineType(Enum):
    """Jenis-jenis pipeline yang didukung."""
    TEXT_TO_VIDEO = "text_to_video"
    IMAGE_TO_VIDEO = "image_to_video"
    VIDEO_TO_VIDEO = "video_to_video"
    MEDIA_TO_COMPOSITE = "media_to_composite"


@dataclass
class PipelineConfig:
    """Konfigurasi spesifik untuk pipeline."""
    type: PipelineType
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Text-to-Video specific
    text_content: str = ""
    text_animation: str = "typewriter"  # "typewriter", "fade", "bounce", dll
    font_family: str = "Arial"
    font_size: int = 48
    font_color: str = "#FFFFFF"
    
    # Image-to-Video specific
    ken_burns_effect: bool = True
    zoom_direction: str = "in"  # "in", "out"
    pan_direction: str = "none"  # "none", "left", "right", "up", "down"
    
    # Merge/Combine specific
    transition_type: str = "fade"  # "fade", "dissolve", "wipe", dll
    transition_duration: float = 1.0
    background_music: str = ""
    
    # Common
    duration: float = 10.0  # detik
    aspect_ratio: str = "16:9"  # "16:9", "9:16", "1:1"
    
    def to_dict(self) -> Dict[str, Any]:
        """Konversi ke dictionary."""
        return {
            'type': self.type.value,
            'parameters': self.parameters,
            'text_content': self.text_content,
            'text_animation': self.text_animation,
            'font_family': self.font_family,
            'font_size': self.font_size,
            'font_color': self.font_color,
            'ken_burns_effect': self.ken_burns_effect,
            'zoom_direction': self.zoom_direction,
            'pan_direction': self.pan_direction,
            'transition_type': self.transition_type,
            'transition_duration': self.transition_duration,
            'background_music': self.background_music,
            'duration': self.duration,
            'aspect_ratio': self.aspect_ratio
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PipelineConfig':
        """Buat dari dictionary."""
        data_copy = data.copy()
        data_copy['type'] = PipelineType(data_copy['type'])
        return cls(**data_copy)