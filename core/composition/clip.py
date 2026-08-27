"""
Clip — Media element dengan timing dalam timeline.

Clip adalah referensi temporal ke sebuah Asset, dengan timing absolut
dalam satuan detik (float).

CORRECTION #3:
`transition_out` adalah representasi implementasi dari transition boundary
antara clip ini dan clip berikutnya. Secara semantik, transition adalah
property dari BOUNDARY, bukan intrinsik ke clip.
"""

import uuid
from dataclasses import dataclass, field, asdict
from typing import Dict, Any, Optional
from core.composition.transition import Transition


@dataclass
class Clip:
    """
    Clip — referensi temporal ke asset dengan timing absolut.
    
    SEMANTIC NOTE (Correction #3):
    `transition_out` merepresentasikan transition boundary antara clip ini
    dan clip berikutnya pada track yang sama. Ini adalah convenience
    representasi; secara konseptual, transition adalah property dari
    boundary (clip, next_clip).
    """
    id: str
    asset_id: str
    start_time: float  # seconds, absolute
    duration: float    # seconds, must be positive
    
    # Effects (provider-agnostic)
    effects: Dict[str, Any] = field(default_factory=dict)
    
    # Transition to next clip (boundary representation)
    transition_out: Optional[Transition] = None
    
    @property
    def end_time(self) -> float:
        """End time absolut dari clip."""
        return self.start_time + self.duration
    
    def to_dict(self) -> Dict[str, Any]:
        result = {
            'id': self.id,
            'asset_id': self.asset_id,
            'start_time': self.start_time,
            'duration': self.duration,
            'effects': self.effects,
            'transition_out': self.transition_out.to_dict() if self.transition_out else None
        }
        return result
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Clip':
        transition_data = data.get('transition_out')
        transition = Transition.from_dict(transition_data) if transition_data else None
        
        return cls(
            id=data['id'],
            asset_id=data['asset_id'],
            start_time=data['start_time'],
            duration=data['duration'],
            effects=data.get('effects', {}),
            transition_out=transition
        )
    
    def validate(self) -> list:
        """Validasi clip."""
        errors = []
        
        if self.duration <= 0:
            errors.append(f"Clip {self.id}: duration must be positive")
        
        if self.start_time < 0:
            errors.append(f"Clip {self.id}: start_time cannot be negative")
        
        if not self.asset_id:
            errors.append(f"Clip {self.id}: asset_id is required")
        
        if self.transition_out:
            transition_errors = self.transition_out.validate()
            for err in transition_errors:
                errors.append(f"Clip {self.id} transition: {err}")
        
        return errors