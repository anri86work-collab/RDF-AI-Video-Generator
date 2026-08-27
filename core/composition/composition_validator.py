"""
CompositionValidator — Validasi Composition structure.

CORRECTION ROUND:
- Font resolution (Correction #1)
- duration=None validation (Correction #2)
- Transition boundary symmetry (Correction #3)
- Zero-duration clip rejection (Correction #3)
- Explicit tolerance constant (Correction #4)
"""

from dataclasses import dataclass, field
from typing import List, Set, Optional
from core.composition.composition import Composition, Asset
from core.composition.font_resolver import FontResolver, FontNotFoundError


# Explicit tolerance constant (Correction #4)
OVERLAP_TOLERANCE = 0.001  # 1 millisecond


@dataclass
class ValidationResult:
    """Hasil validasi composition."""
    is_valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    def add_error(self, message: str) -> None:
        self.errors.append(message)
        self.is_valid = False
    
    def add_warning(self, message: str) -> None:
        self.warnings.append(message)


class CompositionValidator:
    """
    Validator untuk Composition.
    
    CORRECTION ROUND:
    - Font resolution via FontResolver
    - duration=None: start_time >= timeline_end → ERROR
    - Transition: validate both outgoing and incoming clips
    - Zero-duration clips → ERROR
    - Explicit OVERLAP_TOLERANCE constant
    """
    
    def __init__(self, font_resolver: Optional[FontResolver] = None):
        """
        Initialize validator.
        
        Args:
            font_resolver: FontResolver instance. If None, create default.
        """
        self.font_resolver = font_resolver or FontResolver()
    
    def validate(self, composition: Composition) -> ValidationResult:
        """Validasi composition secara menyeluruh."""
        result = ValidationResult(is_valid=True)
        
        # 1. Basic model validation
        self._validate_models(composition, result)
        
        # 2. Asset reference validation
        self._validate_asset_references(composition, result)
        
        # 3. Zero-duration clip validation (Correction #3)
        self._validate_clip_durations(composition, result)
        
        # 4. Timeline overlap validation
        self._validate_timeline_overlaps(composition, result)
        
        # 5. Transition boundary validation (Correction #3)
        self._validate_transition_boundaries(composition, result)
        
        # 6. Audio duration validation (Correction #2)
        self._validate_audio_durations(composition, result)
        
        # 7. Text overlay timing validation
        self._validate_overlay_timing(composition, result)
        
        # 8. Font reference validation (Correction #1)
        self._validate_font_references(composition, result)
        
        # 9. Overall duration check
        self._validate_duration(composition, result)
        
        return result
    
    def _validate_models(self, composition: Composition, result: ValidationResult) -> None:
        """Validasi basic model constraints."""
        errors = composition.validate()
        for error in errors:
            result.add_error(error)
    
    def _validate_asset_references(self, composition: Composition, result: ValidationResult) -> None:
        """Validasi semua asset references valid."""
        asset_ids = {asset.id for asset in composition.assets}
        
        for track in composition.timeline.video_tracks:
            for clip in track.clips:
                if clip.asset_id not in asset_ids:
                    result.add_error(
                        f"Clip {clip.id} references unknown asset: {clip.asset_id}"
                    )
        
        for track in composition.timeline.audio_tracks:
            for elem in track.elements:
                if elem.asset_id not in asset_ids:
                    result.add_error(
                        f"AudioElement {elem.id} references unknown asset: {elem.asset_id}"
                    )
    
    def _validate_clip_durations(self, composition: Composition, result: ValidationResult) -> None:
        """
        CORRECTION #3:
        Reject zero-duration clips explicitly.
        """
        for track in composition.timeline.video_tracks:
            for clip in track.clips:
                if clip.duration <= 0:
                    result.add_error(
                        f"Clip {clip.id}: duration must be positive "
                        f"(got {clip.duration}s)"
                    )
    
    def _validate_timeline_overlaps(self, composition: Composition, result: ValidationResult) -> None:
        """
        Validasi overlap pada video track.
        
        CORRECTION #4:
        Use explicit OVERLAP_TOLERANCE constant.
        """
        for track in composition.timeline.video_tracks:
            clips = sorted(track.clips, key=lambda c: c.start_time)
            
            for i in range(len(clips) - 1):
                current = clips[i]
                next_clip = clips[i + 1]
                
                # Check overlap
                if current.end_time > next_clip.start_time:
                    overlap_amount = current.end_time - next_clip.start_time
                    
                    # Check if overlap is explained by transition
                    if current.transition_out is None:
                        result.add_error(
                            f"Unintentional overlap between clip {current.id} "
                            f"and {next_clip.id}: {overlap_amount:.3f}s overlap "
                            f"without transition"
                        )
                    else:
                        # Transition-defined overlap
                        transition_duration = current.transition_out.duration
                        
                        # Use explicit tolerance constant
                        difference = abs(overlap_amount - transition_duration)
                        
                        if difference > OVERLAP_TOLERANCE:
                            result.add_error(
                                f"Transition-defined overlap mismatch for clips "
                                f"{current.id} and {next_clip.id}: "
                                f"overlap={overlap_amount:.3f}s, "
                                f"transition_duration={transition_duration:.3f}s, "
                                f"difference={difference:.6f}s > tolerance={OVERLAP_TOLERANCE}s"
                            )
    
    def _validate_transition_boundaries(self, composition: Composition, result: ValidationResult) -> None:
        """
        CORRECTION #3:
        Validate transition against BOTH outgoing and incoming clips.
        
        Invariant:
        transition.duration < outgoing clip duration
        AND
        transition.duration < incoming clip duration
        """
        for track in composition.timeline.video_tracks:
            clips = sorted(track.clips, key=lambda c: c.start_time)
            
            for i, clip in enumerate(clips):
                if clip.transition_out is not None:
                    transition = clip.transition_out
                    
                    # Check if there's a next clip
                    if i == len(clips) - 1:
                        result.add_error(
                            f"Clip {clip.id} has transition_out but is the last clip "
                            f"on track {track.id}"
                        )
                        continue
                    
                    next_clip = clips[i + 1]
                    
                    # Validate against outgoing clip (clip)
                    if transition.duration >= clip.duration:
                        result.add_error(
                            f"Transition from {clip.id} to {next_clip.id}: "
                            f"transition duration ({transition.duration:.3f}s) "
                            f"must be less than outgoing clip duration "
                            f"({clip.duration:.3f}s)"
                        )
                    
                    # Validate against incoming clip (next_clip)
                    if transition.duration >= next_clip.duration:
                        result.add_error(
                            f"Transition from {clip.id} to {next_clip.id}: "
                            f"transition duration ({transition.duration:.3f}s) "
                            f"must be less than incoming clip duration "
                            f"({next_clip.duration:.3f}s)"
                        )
    
    def _validate_audio_durations(self, composition: Composition, result: ValidationResult) -> None:
        """
        CORRECTION #2:
        Validate duration=None resolution.
        
        Invariant:
        duration=None + start_time < timeline_end = resolvable
        start_time >= timeline_end = invalid semantic state → ERROR
        """
        timeline_duration = composition.timeline.total_duration
        
        for track in composition.timeline.audio_tracks:
            for elem in track.elements:
                if elem.duration is None:
                    # Check if resolvable
                    if elem.start_time >= timeline_duration:
                        result.add_error(
                            f"AudioElement {elem.id}: start_time ({elem.start_time:.3f}s) "
                            f">= timeline duration ({timeline_duration:.3f}s). "
                            f"Cannot resolve duration=None to positive value."
                        )
    
    def _validate_overlay_timing(self, composition: Composition, result: ValidationResult) -> None:
        """Validasi timing text overlays."""
        # Overlay timing divalidasi oleh model validation
        pass
    
    def _validate_font_references(self, composition: Composition, result: ValidationResult) -> None:
        """
        CORRECTION #1:
        Validate font references via FontResolver.
        
        Missing font → ERROR (not warning).
        """
        for track in composition.timeline.overlay_tracks:
            for overlay in track.overlays:
                try:
                    # Attempt to resolve font
                    resolved = self.font_resolver.resolve(overlay.font)
                    # Font resolved successfully
                except FontNotFoundError as e:
                    result.add_error(
                        f"TextOverlay {overlay.id}: {str(e)}"
                    )
    
    def _validate_duration(self, composition: Composition, result: ValidationResult) -> None:
        """Validasi total duration."""
        if composition.timeline.total_duration <= 0:
            result.add_error("Composition total duration must be positive")