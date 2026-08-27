"""
OverlayTrack — Track untuk text overlays.
"""

from dataclasses import dataclass, field
from typing import List
from core.composition.track import Track
from core.composition.text_overlay import TextOverlay


@dataclass
class OverlayTrack(Track):
    """Track untuk text overlays."""
    id: str = "overlay_track_0"
    overlays: List[TextOverlay] = field(default_factory=list)
    
    @property
    def track_type(self) -> str:
        return "overlay"
    
    @property
    def end_time(self) -> float:
        if not self.overlays:
            return 0.0
        return max(overlay.end_time for overlay in self.overlays)
    
    def add_overlay(self, overlay: TextOverlay) -> None:
        """Tambah text overlay ke track."""
        self.overlays.append(overlay)
        self.overlays.sort(key=lambda o: o.start_time)
    
    def to_dict(self) -> dict:
        return {
            'track_type': 'overlay',
            'id': self.id,
            'overlays': [overlay.to_dict() for overlay in self.overlays]
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'OverlayTrack':
        overlays = [TextOverlay.from_dict(o) for o in data.get('overlays', [])]
        return cls(
            id=data.get('id', 'overlay_track_0'),
            overlays=overlays
        )
    
    def validate(self) -> list:
        """Validasi overlay track."""
        errors = []
        
        for overlay in self.overlays:
            errors.extend(overlay.validate())
        
        return errors