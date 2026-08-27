"""
AudioTrack — Track untuk audio elements.

CORRECTION #6: Phase 4 MVP mendukung satu logical AudioTrack
yang dapat berisi multiple AudioElements. Fokus rendering: BGM.
"""

from dataclasses import dataclass, field
from typing import List
from core.composition.track import Track
from core.composition.audio_element import AudioElement


@dataclass
class AudioTrack(Track):
    """
    Track untuk audio elements.
    
    CORRECTION #6:
    Satu logical AudioTrack dapat berisi multiple AudioElements.
    Phase 4 MVP fokus rendering ke BGM.
    """
    id: str = "audio_track_0"
    elements: List[AudioElement] = field(default_factory=list)
    
    @property
    def track_type(self) -> str:
        return "audio"
    
    @property
    def end_time(self) -> float:
        """
        End time maksimum dari semua elements.
        
        CORRECTION #5: elements dengan duration=None tidak dihitung di sini.
        Mereka akan di-resolve oleh Planner saat total_duration diketahui.
        """
        end_times = []
        for elem in self.elements:
            if elem.has_concrete_duration:
                end_times.append(elem.start_time + elem.duration)
        
        if not end_times:
            return 0.0
        return max(end_times)
    
    def add_element(self, element: AudioElement) -> None:
        """Tambah audio element ke track."""
        self.elements.append(element)
        self.elements.sort(key=lambda e: e.start_time)
    
    def to_dict(self) -> dict:
        return {
            'track_type': 'audio',
            'id': self.id,
            'elements': [elem.to_dict() for elem in self.elements]
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'AudioTrack':
        elements = [AudioElement.from_dict(e) for e in data.get('elements', [])]
        return cls(
            id=data.get('id', 'audio_track_0'),
            elements=elements
        )
    
    def validate(self) -> list:
        """Validasi audio track."""
        errors = []
        
        for elem in self.elements:
            errors.extend(elem.validate())
        
        return errors