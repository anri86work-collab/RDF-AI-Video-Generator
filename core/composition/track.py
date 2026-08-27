"""
Track — Base abstraction untuk semua jenis track.

Track adalah container untuk elements yang berjalan paralel dalam timeline.
"""

from abc import ABC, abstractmethod
from typing import List


class Track(ABC):
    """Base class untuk semua track types."""
    
    @property
    @abstractmethod
    def track_type(self) -> str:
        """Jenis track: 'video', 'audio', 'overlay'."""
        pass
    
    @property
    @abstractmethod
    def end_time(self) -> float:
        """End time maksimum dari semua elements di track ini."""
        pass
    
    @abstractmethod
    def validate(self) -> list:
        """Validasi track."""
        pass
    
    @abstractmethod
    def to_dict(self) -> dict:
        """Serialize ke dictionary."""
        pass