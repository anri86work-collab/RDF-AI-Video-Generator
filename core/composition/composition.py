"""
Composition — Root container untuk Composition.

Composition adalah self-contained, time-structured assembly of media elements
yang dapat dideskripsikan, divalidasi, direncanakan, dan dirender sebagai
single coherent output artifact.
"""

import json
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, List, Optional

from core.composition.composition_config import CompositionConfig
from core.composition.timeline import Timeline
from core.composition.video_track import VideoTrack
from core.composition.audio_track import AudioTrack
from core.composition.overlay_track import OverlayTrack


@dataclass
class Asset:
    """Referensi ke media asset (image, video, audio)."""
    id: str
    type: str  # "image", "video", "audio"
    path: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'type': self.type,
            'path': self.path,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Asset':
        return cls(
            id=data['id'],
            type=data['type'],
            path=data['path'],
            metadata=data.get('metadata', {})
        )


@dataclass
class Composition:
    """
    Root container Composition.
    
    Composition adalah first-class RDF abstraction yang mendeskripsikan
    video sebagai structured temporal assembly, bukan sebagai list of
    FFmpeg commands.
    """
    id: str
    name: str
    config: CompositionConfig
    timeline: Timeline
    assets: List[Asset] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    modified_at: str = field(default_factory=lambda: datetime.now().isoformat())
    version: str = "1.0"
    
    def get_asset(self, asset_id: str) -> Optional[Asset]:
        """Dapatkan asset berdasarkan ID."""
        for asset in self.assets:
            if asset.id == asset_id:
                return asset
        return None
    
    def add_asset(self, asset: Asset) -> None:
        """Tambah asset."""
        self.assets.append(asset)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'config': self.config.to_dict(),
            'timeline': self.timeline.to_dict(),
            'assets': [a.to_dict() for a in self.assets],
            'metadata': self.metadata,
            'created_at': self.created_at,
            'modified_at': self.modified_at,
            'version': self.version
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Composition':
        config = CompositionConfig.from_dict(data['config'])
        timeline = Timeline.from_dict(data['timeline'])
        assets = [Asset.from_dict(a) for a in data.get('assets', [])]
        
        return cls(
            id=data['id'],
            name=data['name'],
            config=config,
            timeline=timeline,
            assets=assets,
            metadata=data.get('metadata', {}),
            created_at=data.get('created_at', datetime.now().isoformat()),
            modified_at=data.get('modified_at', datetime.now().isoformat()),
            version=data.get('version', '1.0')
        )
    
    def save(self, filepath: str) -> bool:
        """Save composition ke file JSON."""
        try:
            self.modified_at = datetime.now().isoformat()
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving composition: {e}")
            return False
    
    @classmethod
    def load(cls, filepath: str) -> Optional['Composition']:
        """Load composition dari file JSON."""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return cls.from_dict(data)
        except Exception as e:
            print(f"Error loading composition: {e}")
            return None
    
    def validate(self) -> list:
        """Validasi composition (basic, detailed validation di Validator)."""
        errors = []
        
        errors.extend(self.config.validate())
        errors.extend(self.timeline.validate())
        
        return errors