"""
Project Model - Representasi dari RDF Video Project.

Ini adalah konsep sentral: video processing bukan sekadar input→output,
tapi sistem project management yang bisa save/load/continue editing.
"""

import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class Canvas:
    """Canvas/area kerja video."""
    width: int = 1920
    height: int = 1080
    fps: int = 30
    background_color: str = "#000000"


@dataclass
class Asset:
    """Asset yang digunakan dalam project (gambar, video, audio, dll)."""
    id: str
    type: str  # "image", "video", "audio", "text"
    path: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Clip:
    """Clip/komponen video dalam timeline."""
    id: str
    asset_id: str
    start_time: float  # detik
    duration: float  # detik
    track: int  # track number (0 = video utama, 1 = overlay, dst)
    effects: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class AudioTrack:
    """Track audio dalam project."""
    id: str
    asset_id: str
    start_time: float
    volume: float = 1.0
    fade_in: float = 0.0
    fade_out: float = 0.0


@dataclass
class SubtitleTrack:
    """Track subtitle dalam project."""
    id: str
    text: str
    start_time: float
    end_time: float
    style: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Transition:
    """Transisi antara clip."""
    id: str
    from_clip_id: str
    to_clip_id: str
    type: str  # "fade", "dissolve", "wipe", dll
    duration: float = 1.0


@dataclass
class RenderSettings:
    """Pengaturan render."""
    output_path: str = ""
    format: str = "mp4"
    codec: str = "h264"
    quality: str = "high"  # "low", "medium", "high", "ultra"
    bitrate: Optional[str] = None


@dataclass
class Project:
    """
    RDF Video Project - Unit utama dari pekerjaan.
    
    Project berisi semua informasi yang dibutuhkan untuk membuat video:
    - Metadata (nama, tanggal, dll)
    - Canvas (ukuran, FPS, dll)
    - Timeline (clips, audio, subtitle, transitions)
    - Assets (file yang digunakan)
    - Render settings
    """
    
    # Metadata
    name: str = "Untitled Project"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    modified_at: str = field(default_factory=lambda: datetime.now().isoformat())
    version: str = "1.0"
    
    # Canvas
    canvas: Canvas = field(default_factory=Canvas)
    
    # Assets
    assets: List[Asset] = field(default_factory=list)
    
    # Timeline
    clips: List[Clip] = field(default_factory=list)
    audio_tracks: List[AudioTrack] = field(default_factory=list)
    subtitle_tracks: List[SubtitleTrack] = field(default_factory=list)
    transitions: List[Transition] = field(default_factory=list)
    
    # Settings
    render_settings: RenderSettings = field(default_factory=RenderSettings)
    
    # Custom metadata (untuk pipeline-specific data)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Konversi project ke dictionary untuk save ke JSON."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Project':
        """Buat project dari dictionary (load dari JSON)."""
        # Konversi nested dictionaries ke dataclass
        canvas = Canvas(**data.get('canvas', {}))
        render_settings = RenderSettings(**data.get('render_settings', {}))
        
        assets = [Asset(**a) for a in data.get('assets', [])]
        clips = [Clip(**c) for c in data.get('clips', [])]
        audio_tracks = [AudioTrack(**a) for a in data.get('audio_tracks', [])]
        subtitle_tracks = [SubtitleTrack(**s) for s in data.get('subtitle_tracks', [])]
        transitions = [Transition(**t) for t in data.get('transitions', [])]
        
        return cls(
            name=data.get('name', 'Untitled Project'),
            created_at=data.get('created_at', datetime.now().isoformat()),
            modified_at=data.get('modified_at', datetime.now().isoformat()),
            version=data.get('version', '1.0'),
            canvas=canvas,
            assets=assets,
            clips=clips,
            audio_tracks=audio_tracks,
            subtitle_tracks=subtitle_tracks,
            transitions=transitions,
            render_settings=render_settings,
            metadata=data.get('metadata', {})
        )
    
    def save(self, filepath: str) -> bool:
        """
        Save project ke file JSON.
        
        Args:
            filepath: Path file JSON
            
        Returns:
            bool: True jika berhasil, False jika gagal
        """
        try:
            self.modified_at = datetime.now().isoformat()
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving project: {e}")
            return False
    
    @classmethod
    def load(cls, filepath: str) -> Optional['Project']:
        """
        Load project dari file JSON.
        
        Args:
            filepath: Path file JSON
            
        Returns:
            Project: Project yang dimuat, atau None jika gagal
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return cls.from_dict(data)
        except Exception as e:
            print(f"Error loading project: {e}")
            return None
    
    def add_asset(self, asset: Asset) -> None:
        """Tambah asset ke project."""
        self.assets.append(asset)
    
    def add_clip(self, clip: Clip) -> None:
        """Tambah clip ke timeline."""
        self.clips.append(clip)
    
    def add_audio_track(self, track: AudioTrack) -> None:
        """Tambah audio track ke timeline."""
        self.audio_tracks.append(track)
    
    def add_subtitle(self, subtitle: SubtitleTrack) -> None:
        """Tambah subtitle ke timeline."""
        self.subtitle_tracks.append(subtitle)
    
    def add_transition(self, transition: Transition) -> None:
        """Tambah transisi."""
        self.transitions.append(transition)