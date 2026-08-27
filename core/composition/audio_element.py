"""
AudioElement — Elemen audio dalam AudioTrack.

CORRECTION #5: duration=None TIDAK boleh di-resolve ke float('inf').
None berarti "extend until resolved timeline end" dan harus di-resolve
ke concrete duration oleh CompositionPlanner.

CORRECTION #6: Phase 4 MVP fokus ke BGM. VOICE, SFX, ducking = future.
"""

import uuid
from dataclasses import dataclass, asdict
from enum import Enum
from typing import Dict, Any, Optional


class AudioRole(Enum):
    """Peran audio element."""
    BGM = "bgm"          # Background music (Phase 4 MVP)
    VOICE = "voice"      # Voice track (future)
    SFX = "sfx"          # Sound effects (future)


@dataclass
class AudioElement:
    """
    Audio element dalam AudioTrack.
    
    CORRECTION #5:
    duration=None berarti "extend until resolved timeline end".
    TIDAK boleh di-resolve ke float('inf') di model layer.
    Concrete duration dihitung oleh CompositionPlanner.
    """
    id: str
    asset_id: str
    start_time: float
    duration: Optional[float] = None  # None = until timeline end
    volume: float = 1.0
    fade_in: float = 0.0
    fade_out: float = 0.0
    role: AudioRole = AudioRole.BGM
    
    def __post_init__(self):
        if isinstance(self.role, str):
            self.role = AudioRole(self.role)
    
    @property
    def has_concrete_duration(self) -> bool:
        """Apakah duration sudah konkret (bukan None)."""
        return self.duration is not None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'asset_id': self.asset_id,
            'start_time': self.start_time,
            'duration': self.duration,  # None preserved
            'volume': self.volume,
            'fade_in': self.fade_in,
            'fade_out': self.fade_out,
            'role': self.role.value
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AudioElement':
        return cls(
            id=data['id'],
            asset_id=data['asset_id'],
            start_time=data['start_time'],
            duration=data.get('duration'),  # Preserve None
            volume=data.get('volume', 1.0),
            fade_in=data.get('fade_in', 0.0),
            fade_out=data.get('fade_out', 0.0),
            role=AudioRole(data.get('role', 'bgm'))
        )
    
    def validate(self) -> list:
        """Validasi audio element."""
        errors = []
        
        if self.start_time < 0:
            errors.append(f"AudioElement {self.id}: start_time cannot be negative")
        
        if self.duration is not None and self.duration <= 0:
            errors.append(f"AudioElement {self.id}: duration must be positive if specified")
        
        if not (0.0 <= self.volume <= 2.0):
            errors.append(f"AudioElement {self.id}: volume must be between 0.0 and 2.0")
        
        if self.fade_in < 0:
            errors.append(f"AudioElement {self.id}: fade_in cannot be negative")
        
        if self.fade_out < 0:
            errors.append(f"AudioElement {self.id}: fade_out cannot be negative")
        
        if not self.asset_id:
            errors.append(f"AudioElement {self.id}: asset_id is required")
        
        return errors