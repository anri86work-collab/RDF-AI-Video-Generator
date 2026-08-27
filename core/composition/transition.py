"""
Transition — Transisi antara dua klip.

CORRECTION #3: transition_out pada Clip adalah representasi implementasi.
Secara semantik, Transition belongs to the BOUNDARY between Clip A and Clip B.

CORRECTION #4: CUT adalah zero-duration direct concatenation, BUKAN xfade operation.
"""

import uuid
from dataclasses import dataclass, asdict
from enum import Enum
from typing import Dict, Any


class TransitionType(Enum):
    """Jenis transisi yang didukung di Phase 4."""
    CUT = "cut"              # Zero-duration direct concatenation
    FADE = "fade"            # Fade transition (xfade)
    DISSOLVE = "dissolve"    # Dissolve transition (xfade)


@dataclass
class Transition:
    """
    Transisi antara dua klip.
    
    SEMANTIC NOTE (Correction #3):
    Transition secara konseptual adalah BOUNDARY antara Clip A dan Clip B.
    Representasi `transition_out` pada Clip adalah convenience implementation;
    secara semantik, transition ini berlaku untuk boundary (clip, next_clip).
    
    CORRECTION #4:
    - CUT: zero-duration, direct concatenation (bukan xfade)
    - FADE/DISSOLVE: transition filter (xfade)
    """
    id: str
    type: TransitionType
    duration: float  # seconds; 0.0 for CUT
    
    def __post_init__(self):
        if isinstance(self.type, str):
            self.type = TransitionType(self.type)
    
    @staticmethod
    def create_cut() -> 'Transition':
        """Factory method untuk CUT transition (zero-duration)."""
        return Transition(
            id=str(uuid.uuid4()),
            type=TransitionType.CUT,
            duration=0.0
        )
    
    @staticmethod
    def create_fade(duration: float = 1.0) -> 'Transition':
        """Factory method untuk FADE transition."""
        if duration <= 0:
            raise ValueError("Fade duration must be positive")
        return Transition(
            id=str(uuid.uuid4()),
            type=TransitionType.FADE,
            duration=duration
        )
    
    @staticmethod
    def create_dissolve(duration: float = 1.0) -> 'Transition':
        """Factory method untuk DISSOLVE transition."""
        if duration <= 0:
            raise ValueError("Dissolve duration must be positive")
        return Transition(
            id=str(uuid.uuid4()),
            type=TransitionType.DISSOLVE,
            duration=duration
        )
    
    @property
    def is_cut(self) -> bool:
        """CUT adalah zero-duration direct concatenation."""
        return self.type == TransitionType.CUT
    
    @property
    def is_xfade(self) -> bool:
        """FADE dan DISSOLVE menggunakan xfade filter."""
        return self.type in (TransitionType.FADE, TransitionType.DISSOLVE)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'type': self.type.value,
            'duration': self.duration
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Transition':
        return cls(
            id=data['id'],
            type=TransitionType(data['type']),
            duration=data['duration']
        )
    
    def validate(self) -> list:
        """Validasi transition."""
        errors = []
        
        if self.duration < 0:
            errors.append("Transition duration cannot be negative")
        
        if self.is_cut and self.duration != 0.0:
            errors.append("CUT transition must have zero duration")
        
        if self.is_xfade and self.duration <= 0:
            errors.append(f"{self.type.value} transition must have positive duration")
        
        return errors