"""
Timeline — Struktur temporal Composition.

CORRECTION #1: Timeline overlap semantics
- Unintentional clip overlap → INVALID
- Transition-defined overlap → VALID

CORRECTION #2: Timeline duration semantics
- total_duration = max(end_time) across all elements
- Bukan sum(clip.duration)
"""

from dataclasses import dataclass, field
from typing import List, Optional
from core.composition.video_track import VideoTrack
from core.composition.audio_track import AudioTrack
from core.composition.overlay_track import OverlayTrack


@dataclass
class Timeline:
    """
    Timeline Composition.
    
    CORRECTION #1:
    Validator harus membedakan unintentional overlap (ERROR)
    dengan transition-defined overlap (VALID).
    
    CORRECTION #2:
    total_duration dihitung dari max(end_time) semua elements,
    bukan sum durations.
    """
    video_tracks: List[VideoTrack] = field(default_factory=list)
    audio_tracks: List[AudioTrack] = field(default_factory=list)
    overlay_tracks: List[OverlayTrack] = field(default_factory=list)
    
    def add_video_track(self, track: VideoTrack) -> None:
        self.video_tracks.append(track)
    
    def add_audio_track(self, track: AudioTrack) -> None:
        self.audio_tracks.append(track)
    
    def add_overlay_track(self, track: OverlayTrack) -> None:
        self.overlay_tracks.append(track)
    
    def get_primary_video_track(self) -> Optional[VideoTrack]:
        """Dapatkan video track utama (index 0)."""
        return self.video_tracks[0] if self.video_tracks else None
    
    def get_primary_audio_track(self) -> Optional[AudioTrack]:
        """Dapatkan audio track utama (index 0)."""
        return self.audio_tracks[0] if self.audio_tracks else None
    
    def get_primary_overlay_track(self) -> Optional[OverlayTrack]:
        """Dapatkan overlay track utama (index 0)."""
        return self.overlay_tracks[0] if self.overlay_tracks else None
    
    @property
    def total_duration(self) -> float:
        """
        CORRECTION #2:
        Total duration = max(end_time) across all timeline elements.
        
        Catatan: audio elements dengan duration=None tidak dihitung di sini.
        Mereka akan di-resolve oleh Planner.
        """
        durations = []
        
        for track in self.video_tracks:
            durations.append(track.end_time)
        
        for track in self.audio_tracks:
            durations.append(track.end_time)
        
        for track in self.overlay_tracks:
            durations.append(track.end_time)
        
        if not durations:
            return 0.0
        
        return max(durations)
    
    def to_dict(self) -> dict:
        return {
            'video_tracks': [t.to_dict() for t in self.video_tracks],
            'audio_tracks': [t.to_dict() for t in self.audio_tracks],
            'overlay_tracks': [t.to_dict() for t in self.overlay_tracks]
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Timeline':
        video_tracks = [VideoTrack.from_dict(t) for t in data.get('video_tracks', [])]
        audio_tracks = [AudioTrack.from_dict(t) for t in data.get('audio_tracks', [])]
        overlay_tracks = [OverlayTrack.from_dict(t) for t in data.get('overlay_tracks', [])]
        
        return cls(
            video_tracks=video_tracks,
            audio_tracks=audio_tracks,
            overlay_tracks=overlay_tracks
        )
    
    def validate(self) -> list:
        """Validasi timeline (basic, overlap validation di Validator)."""
        errors = []
        
        for track in self.video_tracks:
            errors.extend(track.validate())
        
        for track in self.audio_tracks:
            errors.extend(track.validate())
        
        for track in self.overlay_tracks:
            errors.extend(track.validate())
        
        return errors