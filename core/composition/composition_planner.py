"""
CompositionPlanner — Translate Composition ke RenderPlan.

CORRECTION ROUND:
- duration=None: no silent repair, assume validator already rejected invalid states
- Font resolution: include resolved font path in RenderPlan
"""

import uuid
from typing import List
from core.composition.composition import Composition
from core.composition.render_plan import RenderPlan, RenderStep, RenderOperation
from core.composition.audio_element import AudioElement
from core.composition.font_resolver import FontResolver, FontNotFoundError


class CompositionPlanner:
    """
    Planner yang menerjemahkan Composition menjadi RenderPlan.
    
    CORRECTION ROUND:
    - No silent repair of invalid semantic states
    - Font resolution included in RenderPlan
    """
    
    def __init__(self, font_resolver: FontResolver = None):
        """
        Initialize planner.
        
        Args:
            font_resolver: FontResolver instance. If None, create default.
        """
        self.font_resolver = font_resolver or FontResolver()
    
    def plan(self, composition: Composition) -> RenderPlan:
        """
        Translate Composition → RenderPlan.
        
        Assumes composition has been validated.
        Invalid semantic states should have been rejected by validator.
        """
        steps: List[RenderStep] = []
        
        # 1. Normalize clips
        video_track = composition.timeline.get_primary_video_track()
        if video_track:
            for clip in video_track.clips:
                step = self._create_normalize_clip_step(clip, composition)
                steps.append(step)
            
            # 2. Apply transitions
            for clip in video_track.clips:
                if clip.transition_out:
                    next_clip = self._find_next_clip(video_track, clip)
                    if next_clip:
                        step = self._create_transition_step(clip, next_clip, clip.transition_out)
                        steps.append(step)
            
            # 3. Concatenate clips
            if len(video_track.clips) > 1:
                step = self._create_concatenate_step(video_track)
                steps.append(step)
        
        # 4. Mix audio
        audio_track = composition.timeline.get_primary_audio_track()
        if audio_track and audio_track.elements:
            resolved_elements = self._resolve_audio_durations(
                audio_track.elements,
                composition.timeline.total_duration
            )
            step = self._create_audio_mix_step(resolved_elements, composition)
            steps.append(step)
        
        # 5. Apply overlays (with font resolution)
        overlay_track = composition.timeline.get_primary_overlay_track()
        if overlay_track and overlay_track.overlays:
            for overlay in overlay_track.overlays:
                step = self._create_overlay_step(overlay)
                steps.append(step)
        
        # 6. Final composite
        step = self._create_final_composite_step(composition)
        steps.append(step)
        
        # Calculate total duration
        total_duration = self._compute_total_duration(composition)
        
        return RenderPlan(
            composition_id=composition.id,
            steps=steps,
            total_duration=total_duration,
            output_config=composition.config.to_dict()
        )
    
    def _compute_total_duration(self, composition: Composition) -> float:
        """Total duration = max(end_time) across all timeline elements."""
        return composition.timeline.total_duration
    
    def _find_next_clip(self, track, current_clip):
        """Cari clip berikutnya setelah current_clip."""
        clips = sorted(track.clips, key=lambda c: c.start_time)
        for i, clip in enumerate(clips):
            if clip.id == current_clip.id and i < len(clips) - 1:
                return clips[i + 1]
        return None
    
    def _resolve_audio_durations(
        self, 
        elements: List[AudioElement], 
        timeline_duration: float
    ) -> List[dict]:
        """
        CORRECTION #2:
        Resolve None duration to concrete duration.
        
        Assumes validator has already rejected invalid states.
        No silent repair with max(0.0, ...).
        """
        resolved = []
        for elem in elements:
            if elem.duration is None:
                # Resolve: extend until timeline end
                # Validator should have ensured start_time < timeline_duration
                concrete_duration = timeline_duration - elem.start_time
                
                # Defensive check (should never happen if validator is correct)
                if concrete_duration <= 0:
                    raise ValueError(
                        f"AudioElement {elem.id}: resolved duration is non-positive "
                        f"({concrete_duration}s). This should have been caught by validator."
                    )
            else:
                concrete_duration = elem.duration
            
            resolved.append({
                'id': elem.id,
                'asset_id': elem.asset_id,
                'start_time': elem.start_time,
                'duration': concrete_duration,
                'volume': elem.volume,
                'fade_in': elem.fade_in,
                'fade_out': elem.fade_out,
                'role': elem.role.value
            })
        
        return resolved
    
    def _create_normalize_clip_step(self, clip, composition) -> RenderStep:
        """Buat step untuk normalize clip."""
        return RenderStep(
            id=str(uuid.uuid4()),
            operation=RenderOperation.NORMALIZE_CLIP,
            parameters={
                'clip_id': clip.id,
                'asset_id': clip.asset_id,
                'start_time': clip.start_time,
                'duration': clip.duration,
                'effects': clip.effects,
                'width': composition.config.width,
                'height': composition.config.height,
                'fps': composition.config.fps
            }
        )
    
    def _create_transition_step(self, from_clip, to_clip, transition) -> RenderStep:
        """Buat step untuk apply transition."""
        return RenderStep(
            id=str(uuid.uuid4()),
            operation=RenderOperation.APPLY_TRANSITION,
            parameters={
                'transition_id': transition.id,
                'transition_type': transition.type.value,
                'duration': transition.duration,
                'source_clip_id': from_clip.id,
                'target_clip_id': to_clip.id
            }
        )
    
    def _create_concatenate_step(self, track) -> RenderStep:
        """Buat step untuk concatenate clips."""
        return RenderStep(
            id=str(uuid.uuid4()),
            operation=RenderOperation.CONCATENATE_CLIPS,
            parameters={
                'track_id': track.id,
                'clip_ids': [clip.id for clip in track.clips]
            }
        )
    
    def _create_audio_mix_step(self, resolved_elements, composition) -> RenderStep:
        """Buat step untuk mix audio."""
        return RenderStep(
            id=str(uuid.uuid4()),
            operation=RenderOperation.MIX_AUDIO,
            parameters={
                'audio_elements': resolved_elements,
                'total_duration': composition.timeline.total_duration
            }
        )
    
    def _create_overlay_step(self, overlay) -> RenderStep:
        """
        Buat step untuk apply text overlay.
        
        CORRECTION #1:
        Include resolved font path in parameters.
        """
        # Resolve font
        try:
            resolved_font = self.font_resolver.resolve(overlay.font)
            font_path = resolved_font.path
        except FontNotFoundError:
            # Should not happen if validator is correct
            raise ValueError(
                f"TextOverlay {overlay.id}: font '{overlay.font}' cannot be resolved. "
                f"This should have been caught by validator."
            )
        
        return RenderStep(
            id=str(uuid.uuid4()),
            operation=RenderOperation.APPLY_OVERLAY,
            parameters={
                'overlay_id': overlay.id,
                'text': overlay.text,
                'font': overlay.font,  # Keep original name for reference
                'font_path': font_path,  # Resolved path for provider
                'font_size': overlay.font_size,
                'color': overlay.color,
                'opacity': overlay.opacity,
                'position': overlay.position.value,
                'start_time': overlay.start_time,
                'duration': overlay.duration
            }
        )
    
    def _create_final_composite_step(self, composition) -> RenderStep:
        """Buat step untuk final composite."""
        return RenderStep(
            id=str(uuid.uuid4()),
            operation=RenderOperation.FINAL_COMPOSITE,
            parameters={
                'width': composition.config.width,
                'height': composition.config.height,
                'fps': composition.config.fps,
                'aspect_ratio': composition.config.aspect_ratio,
                'output_format': composition.config.output_settings.format
            }
        )