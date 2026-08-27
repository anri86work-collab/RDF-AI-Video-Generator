"""Unit tests untuk CompositionPlanner."""

import os
import tempfile
import shutil
from core.composition.composition import Composition, Asset
from core.composition.composition_config import CompositionConfig
from core.composition.timeline import Timeline
from core.composition.video_track import VideoTrack
from core.composition.audio_track import AudioTrack
from core.composition.overlay_track import OverlayTrack
from core.composition.clip import Clip
from core.composition.transition import Transition
from core.composition.audio_element import AudioElement
from core.composition.text_overlay import TextOverlay
from core.composition.composition_planner import CompositionPlanner
from core.composition.render_plan import RenderOperation
from core.composition.font_resolver import FontResolver


def _create_mock_font_resolver():
    """
    Helper untuk membuat mock FontResolver dengan temporary fonts directory.
    
    Returns:
        tuple: (FontResolver, temp_dir_path)
    """
    temp_dir = tempfile.mkdtemp()
    
    # Create dummy font files
    for font_name in ['Arial', 'Helvetica', 'Times']:
        font_path = os.path.join(temp_dir, f"{font_name}.ttf")
        with open(font_path, 'w') as f:
            f.write("dummy font data")
    
    resolver = FontResolver(fonts_dir=temp_dir)
    return resolver, temp_dir


def test_simple_composition_plan():
    """Test planning composition sederhana."""
    config = CompositionConfig()
    timeline = Timeline()
    
    video_track = VideoTrack()
    video_track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=5.0))
    video_track.add_clip(Clip(id="c2", asset_id="a2", start_time=5.0, duration=5.0))
    timeline.add_video_track(video_track)
    
    comp = Composition(
        id="test",
        name="Test",
        config=config,
        timeline=timeline
    )
    
    planner = CompositionPlanner()
    plan = planner.plan(comp)
    
    assert plan.composition_id == "test"
    assert plan.total_duration == 10.0
    assert len(plan.steps) > 0
    
    # Check operations
    operations = [step.operation for step in plan.steps]
    assert RenderOperation.NORMALIZE_CLIP in operations
    assert RenderOperation.CONCATENATE_CLIPS in operations
    assert RenderOperation.FINAL_COMPOSITE in operations
    
    print("✓ test_simple_composition_plan PASSED")


def test_audio_none_duration_resolution():
    """
    CORRECTION #5:
    Planner resolve None duration ke concrete duration.
    """
    config = CompositionConfig()
    timeline = Timeline()
    
    # Video: 10s
    video_track = VideoTrack()
    video_track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=10.0))
    timeline.add_video_track(video_track)
    
    # Audio: duration=None (should resolve to 10s)
    audio_track = AudioTrack()
    audio_track.add_element(AudioElement(
        id="ae1", asset_id="bgm1", start_time=0, duration=None
    ))
    timeline.add_audio_track(audio_track)
    
    comp = Composition(
        id="test",
        name="Test",
        config=config,
        timeline=timeline
    )
    
    planner = CompositionPlanner()
    plan = planner.plan(comp)
    
    # Find MIX_AUDIO step
    mix_step = None
    for step in plan.steps:
        if step.operation == RenderOperation.MIX_AUDIO:
            mix_step = step
            break
    
    assert mix_step is not None
    
    # Check resolved duration
    audio_elements = mix_step.parameters['audio_elements']
    assert len(audio_elements) == 1
    assert audio_elements[0]['duration'] == 10.0  # Resolved to concrete
    
    print("✓ test_audio_none_duration_resolution PASSED")


def test_render_plan_provider_agnostic():
    """
    CORRECTION #7:
    RenderPlan parameters TIDAK boleh mengandung FFmpeg command strings.
    """
    config = CompositionConfig()
    timeline = Timeline()
    
    video_track = VideoTrack()
    video_track.add_clip(
        Clip(
            id="c1", asset_id="a1", start_time=0, duration=5.0,
            transition_out=Transition.create_fade(1.0)
        )
    )
    video_track.add_clip(Clip(id="c2", asset_id="a2", start_time=4.0, duration=5.0))
    timeline.add_video_track(video_track)
    
    comp = Composition(
        id="test",
        name="Test",
        config=config,
        timeline=timeline
    )
    
    planner = CompositionPlanner()
    plan = planner.plan(comp)
    
    # Check no FFmpeg commands in parameters
    import json
    plan_json = json.dumps(plan.to_dict())
    
    forbidden = ['ffmpeg', 'xfade', 'drawtext', '-vf', '-filter']
    for keyword in forbidden:
        assert keyword not in plan_json.lower(), \
            f"RenderPlan contains provider-specific keyword: {keyword}"
    
    print("✓ test_render_plan_provider_agnostic PASSED")


def test_transition_in_plan():
    """Test transition direpresentasikan di plan."""
    config = CompositionConfig()
    timeline = Timeline()
    
    video_track = VideoTrack()
    video_track.add_clip(
        Clip(
            id="c1", asset_id="a1", start_time=0, duration=5.0,
            transition_out=Transition.create_dissolve(1.0)
        )
    )
    video_track.add_clip(Clip(id="c2", asset_id="a2", start_time=4.0, duration=5.0))
    timeline.add_video_track(video_track)
    
    comp = Composition(
        id="test",
        name="Test",
        config=config,
        timeline=timeline
    )
    
    planner = CompositionPlanner()
    plan = planner.plan(comp)
    
    # Find transition step
    transition_step = None
    for step in plan.steps:
        if step.operation == RenderOperation.APPLY_TRANSITION:
            transition_step = step
            break
    
    assert transition_step is not None
    assert transition_step.parameters['transition_type'] == 'dissolve'
    assert transition_step.parameters['duration'] == 1.0
    assert transition_step.parameters['source_clip_id'] == 'c1'
    assert transition_step.parameters['target_clip_id'] == 'c2'
    
    print("✓ test_transition_in_plan PASSED")


def test_text_overlay_in_plan():
    """Test text overlay direpresentasikan di plan dengan font resolution."""
    # Create mock font resolver
    resolver, temp_dir = _create_mock_font_resolver()
    
    try:
        config = CompositionConfig()
        timeline = Timeline()
        
        video_track = VideoTrack()
        video_track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=10.0))
        timeline.add_video_track(video_track)
        
        overlay_track = OverlayTrack()
        overlay_track.add_overlay(TextOverlay(
            id="t1", text="Welcome", font="Arial", start_time=2.0, duration=5.0
        ))
        timeline.add_overlay_track(overlay_track)
        
        comp = Composition(
            id="test",
            name="Test",
            config=config,
            timeline=timeline
        )
        
        # Use mock font resolver
        planner = CompositionPlanner(font_resolver=resolver)
        plan = planner.plan(comp)
        
        # Find overlay step
        overlay_step = None
        for step in plan.steps:
            if step.operation == RenderOperation.APPLY_OVERLAY:
                overlay_step = step
                break
        
        assert overlay_step is not None
        assert overlay_step.parameters['text'] == "Welcome"
        assert overlay_step.parameters['font'] == "Arial"
        assert 'font_path' in overlay_step.parameters  # Font resolution included
        assert overlay_step.parameters['start_time'] == 2.0
        assert overlay_step.parameters['duration'] == 5.0
        
        print("✓ test_text_overlay_in_plan PASSED")
    
    finally:
        # Cleanup temporary directory
        shutil.rmtree(temp_dir)


def test_plan_serialization():
    """Test plan serialization."""
    config = CompositionConfig()
    timeline = Timeline()
    
    video_track = VideoTrack()
    video_track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=5.0))
    timeline.add_video_track(video_track)
    
    comp = Composition(
        id="test",
        name="Test",
        config=config,
        timeline=timeline
    )
    
    planner = CompositionPlanner()
    plan = planner.plan(comp)
    
    # Serialize
    data = plan.to_dict()
    
    # Deserialize
    from core.composition.render_plan import RenderPlan
    restored = RenderPlan.from_dict(data)
    
    assert restored.composition_id == plan.composition_id
    assert restored.total_duration == plan.total_duration
    assert len(restored.steps) == len(plan.steps)
    
    print("✓ test_plan_serialization PASSED")


def run_all():
    """Jalankan semua tests."""
    print("\n=== Planner Tests ===")
    test_simple_composition_plan()
    test_audio_none_duration_resolution()
    test_render_plan_provider_agnostic()
    test_transition_in_plan()
    test_text_overlay_in_plan()
    test_plan_serialization()
    print("All planner tests PASSED ✓\n")


if __name__ == "__main__":
    run_all()