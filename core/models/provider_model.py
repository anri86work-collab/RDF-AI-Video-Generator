"""
Provider Model - Informasi tentang provider/engine yang tersedia.

Provider adalah implementasi konkret dari Engine Interface:
- FFmpeg Provider (v1.0)
- Local AI Provider (v2.0+)
- External API Provider (masa depan)
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any
from enum import Enum


class ProviderType(Enum):
    """Jenis provider."""
    FFMPEG = "ffmpeg"
    LOCAL_AI = "local_ai"
    EXTERNAL_API = "external_api"


@dataclass
class ProviderInfo:
    """Informasi tentang sebuah provider."""
    name: str
    type: ProviderType
    version: str
    description: str
    supported_pipelines: List[str]
    requirements: Dict[str, Any] = field(default_factory=dict)
    is_available: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """Konversi ke dictionary."""
        return {
            'name': self.name,
            'type': self.type.value,
            'version': self.version,
            'description': self.description,
            'supported_pipelines': self.supported_pipelines,
            'requirements': self.requirements,
            'is_available': self.is_available
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ProviderInfo':
        """Buat dari dictionary."""
        data_copy = data.copy()
        data_copy['type'] = ProviderType(data_copy['type'])
        return cls(**data_copy)