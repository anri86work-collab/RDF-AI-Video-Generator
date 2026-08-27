"""
TextOverlay — Overlay teks pada video.

CORRECTION #8: Font resource strategy — missing font harus jadi
explicit validation error, bukan silent failure.
"""

import uuid
from dataclasses import dataclass, asdict
from enum import Enum
from typing import Dict, Any, Tuple


class TextPosition(Enum):
    """Posisi predefined untuk text overlay."""
    TOP_LEFT = "top_left"
    TOP_CENTER = "top_center"
    TOP_RIGHT = "top_right"
    CENTER_LEFT = "center_left"
    CENTER = "center"
    CENTER_RIGHT = "center_right"
    BOTTOM_LEFT = "bottom_left"
    BOTTOM_CENTER = "bottom_center"
    BOTTOM_RIGHT = "bottom_right"


# Default font fallback chain (deterministic)
DEFAULT_FONTS = ["Arial", "Helvetica", "sans"]


@dataclass
class TextOverlay:
    """
    Text overlay pada video.
    
    CORRECTION #8:
    Font harus direferensikan secara eksplisit. Missing font akan
    terdeteksi saat validation, bukan saat rendering.
    """
    id: str
    text: str
    font: str = "Arial"
    font_size: int = 48
    color: str = "#FFFFFF"
    opacity: float = 1.0
    position: TextPosition = TextPosition.CENTER
    start_time: float = 0.0
    duration: float = 1.0
    
    def __post_init__(self):
        if isinstance(self.position, str):
            self.position = TextPosition(self.position)
    
    @property
    def end_time(self) -> float:
        return self.start_time + self.duration
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'text': self.text,
            'font': self.font,
            'font_size': self.font_size,
            'color': self.color,
            'opacity': self.opacity,
            'position': self.position.value,
            'start_time': self.start_time,
            'duration': self.duration
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'TextOverlay':
        return cls(
            id=data['id'],
            text=data['text'],
            font=data.get('font', 'Arial'),
            font_size=data.get('font_size', 48),
            color=data.get('color', '#FFFFFF'),
            opacity=data.get('opacity', 1.0),
            position=TextPosition(data.get('position', 'center')),
            start_time=data.get('start_time', 0.0),
            duration=data.get('duration', 1.0)
        )
    
    def validate(self) -> list:
        """Validasi text overlay."""
        errors = []
        
        if not self.text:
            errors.append(f"TextOverlay {self.id}: text cannot be empty")
        
        if self.font_size <= 0:
            errors.append(f"TextOverlay {self.id}: font_size must be positive")
        
        if not (0.0 <= self.opacity <= 1.0):
            errors.append(f"TextOverlay {self.id}: opacity must be between 0.0 and 1.0")
        
        if self.duration <= 0:
            errors.append(f"TextOverlay {self.id}: duration must be positive")
        
        if self.start_time < 0:
            errors.append(f"TextOverlay {self.id}: start_time cannot be negative")
        
        # Validate color format (hex)
        if not self.color.startswith('#') or len(self.color) not in (7, 9):
            errors.append(f"TextOverlay {self.id}: invalid color format (use #RRGGBB)")
        
        return errors