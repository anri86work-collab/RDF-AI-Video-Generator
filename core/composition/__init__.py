"""
RDF Engine #002 — Composition Core (Phase 4A)

Composition Layer adalah abstraksi tingkat tinggi untuk mendeskripsikan,
merakit, menyinkronkan, dan merender multiple media elements sebagai
video composition yang terstruktur.

Prinsip arsitektural:
- Provider independence
- Declarative composition
- Artifact-first thinking
- Deterministic timing
- Serialization safety
"""

from core.composition.composition import Composition
from core.composition.composition_config import CompositionConfig
from core.composition.timeline import Timeline
from core.composition.track import Track
from core.composition.video_track import VideoTrack
from core.composition.audio_track import AudioTrack
from core.composition.overlay_track import OverlayTrack
from core.composition.clip import Clip
from core.composition.transition import Transition, TransitionType
from core.composition.audio_element import AudioElement, AudioRole
from core.composition.text_overlay import TextOverlay, TextPosition
from core.composition.render_plan import RenderPlan, RenderOperation, RenderStep
from core.composition.composition_planner import CompositionPlanner
from core.composition.composition_validator import (
    CompositionValidator, ValidationResult
)

__all__ = [
    'Composition',
    'CompositionConfig',
    'Timeline',
    'Track',
    'VideoTrack',
    'AudioTrack',
    'OverlayTrack',
    'Clip',
    'Transition',
    'TransitionType',
    'AudioElement',
    'AudioRole',
    'TextOverlay',
    'TextPosition',
    'RenderPlan',
    'RenderOperation',
    'RenderStep',
    'CompositionPlanner',
    'CompositionValidator',
    'ValidationResult',
]