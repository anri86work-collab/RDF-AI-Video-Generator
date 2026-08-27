"""
VideoTrack — Track untuk video clips.

VideoTrack berisi ordered list of clips dengan optional transitions.
"""

from dataclasses import dataclass, field
from typing import List, Optional
from core.composition.track import Track
from core.composition.clip import Clip


@dataclass
class VideoTrack(Track):
    """Track untuk video clips."""
    id: str = "video_track_0"
    clips: List[Clip] = field(default_factory=list)
    
    @property
    def track_type(self) -> str:
        return "video"
    
    @property
    def end_time(self) -> float:
        """End time maksimum dari semua clips."""
        if not self.clips:
            return 0.0
        return max(clip.end_time for clip in self.clips)
    
    def add_clip(self, clip: Clip) -> None:
        """Tambah clip ke track."""
        self.clips.append(clip)
        # Sort by start_time untuk konsistensi
        self.clips.sort(key=lambda c: c.start_time)
    
    def get_clip_at(self, time: float) -> Optional[Clip]:
        """Dapatkan clip yang aktif pada waktu tertentu."""
        for clip in self.clips:
            if clip.start_time <= time < clip.end_time:
                return clip
        return None
    
    def to_dict(self) -> dict:
        return {
            'track_type': 'video',
            'id': self.id,
            'clips': [clip.to_dict() for clip in self.clips]
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'VideoTrack':
        clips = [Clip.from_dict(c) for c in data.get('clips', [])]
        return cls(
            id=data.get('id', 'video_track_0'),
            clips=clips
        )
    
    def validate(self) -> list:
        """Validasi video track."""
        errors = []
        
        for clip in self.clips:
            errors.extend(clip.validate())
        
        return errors