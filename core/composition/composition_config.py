"""
CompositionConfig — Konfigurasi global untuk Composition.

Berisi pengaturan output: resolusi, FPS, aspect ratio, format.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, Any, Optional


@dataclass
class OutputSettings:
    """Pengaturan output video."""
    format: str = "mp4"
    codec: str = "h264"
    quality: str = "high"
    bitrate: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'OutputSettings':
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


@dataclass
class CompositionConfig:
    """Konfigurasi global Composition."""
    width: int = 1920
    height: int = 1080
    fps: int = 30
    aspect_ratio: str = "16:9"
    output_settings: OutputSettings = field(default_factory=OutputSettings)
    
    def to_dict(self) -> Dict[str, Any]:
        result = asdict(self)
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CompositionConfig':
        output_data = data.get('output_settings', {})
        output_settings = OutputSettings.from_dict(output_data)
        
        return cls(
            width=data.get('width', 1920),
            height=data.get('height', 1080),
            fps=data.get('fps', 30),
            aspect_ratio=data.get('aspect_ratio', '16:9'),
            output_settings=output_settings
        )
    
    def validate(self) -> list:
        """Validasi konfigurasi."""
        errors = []
        
        if self.width <= 0 or self.height <= 0:
            errors.append("Width and height must be positive")
        
        if self.fps <= 0:
            errors.append("FPS must be positive")
        
        valid_ratios = ["16:9", "9:16", "1:1", "4:3", "21:9"]
        if self.aspect_ratio not in valid_ratios:
            errors.append(f"Invalid aspect ratio: {self.aspect_ratio}")
        
        return errors