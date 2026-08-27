"""
Negative test cases untuk semantic contract validation.

CORRECTION ROUND:
Comprehensive negative tests untuk semua edge cases.
"""

import os
import tempfile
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
from core.composition.composition_validator import CompositionValidator, OVERLAP_TOLERANCE
from core.composition.font_resolver import FontResolver


def _make_validator_with_fonts():
    """Helper untuk buat validator dengan mock fonts."""
    temp_dir = tempfile.mkdtemp()
    # Create dummy fonts
    for font_name in ['Arial', 'Helvetica']:
        font_path = os.path.join(temp_dir, f"{font_name}.ttf")
        with open(font_path, 'w') as f:
            f.write("dummy")
    
    resolver = FontResolver(fonts_dir=temp_dir)
    validator = CompositionValidator(font_resolver=resolver)
    return validator, temp_dir


def _make_composition_with_video_track(clips):
    """Helper untuk buat composition dengan video track."""
    config = CompositionConfig()
    timeline = Timeline()
    track = VideoTrack()
    for clip in clips:
        track.add_clip(clip)
    timeline.add_video_track(track)
    
    comp = Composition(
        id="test",
        name="Test",
        config=config,
        timeline=timeline
    )
    
    for clip in clips:
        comp.add_asset(Asset(id=clip.asset_id, type="image", path=f"{clip.asset_id}.jpg"))
    
    return comp


# === FONT NEGATIVE TESTS ===

def test_unknown_font_error():
    """Test unknown font → ERROR."""
    validator, temp_dir = _make_validator_with_fonts()
    
    config = CompositionConfig()
    timeline = Timeline()
    video_track = VideoTrack()
    video_track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=5.0))
    timeline.add_video_track(video_track)
    
    overlay_track = OverlayTrack()
    overlay_track.add_overlay(TextOverlay(
        id="t1", text="Hello", font="UnknownFont",
        start_time=0, duration=5.0
    ))
    timeline.add_overlay_track(overlay_track)
    
    comp = Composition(id="test", name="Test", config=config, timeline=timeline)
    comp.add_asset(Asset(id="a1", type="image", path="a1.jpg"))
    
    result = validator.validate(comp)
    
    assert not result.is_valid
    assert any("UnknownFont" in e for e in result.errors)
    
    # Cleanup
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_unknown_font_error PASSED")


def test_missing_font_resource():
    """Test missing font resource → ERROR."""
    validator, temp_dir = _make_validator_with_fonts()
    
    config = CompositionConfig()
    timeline = Timeline()
    video_track = VideoTrack()
    video_track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=5.0))
    timeline.add_video_track(video_track)
    
    overlay_track = OverlayTrack()
    overlay_track.add_overlay(TextOverlay(
        id="t1", text="Hello", font="MissingFont",
        start_time=0, duration=5.0
    ))
    timeline.add_overlay_track(overlay_track)
    
    comp = Composition(id="test", name="Test", config=config, timeline=timeline)
    comp.add_asset(Asset(id="a1", type="image", path="a1.jpg"))
    
    result = validator.validate(comp)
    
    assert not result.is_valid
    assert any("MissingFont" in e for e in result.errors)
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_missing_font_resource PASSED")


# === duration=None NEGATIVE TESTS ===

def test_duration_none_start_greater_than_timeline():
    """Test duration=None with start > timeline_end → ERROR."""
    validator, temp_dir = _make_validator_with_fonts()
    
    config = CompositionConfig()
    timeline = Timeline()
    
    # Video: 10s
    video_track = VideoTrack()
    video_track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=10.0))
    timeline.add_video_track(video_track)
    
    # Audio: start=15s (> timeline_end=10s), duration=None
    audio_track = AudioTrack()
    audio_track.add_element(AudioElement(
        id="ae1", asset_id="bgm1", start_time=15.0, duration=None
    ))
    timeline.add_audio_track(audio_track)
    
    comp = Composition(id="test", name="Test", config=config, timeline=timeline)
    comp.add_asset(Asset(id="a1", type="image", path="a1.jpg"))
    comp.add_asset(Asset(id="bgm1", type="audio", path="bgm.mp3"))
    
    result = validator.validate(comp)
    
    assert not result.is_valid
    assert any("start_time" in e and "timeline duration" in e for e in result.errors)
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_duration_none_start_greater_than_timeline PASSED")


def test_duration_none_start_equals_timeline():
    """Test duration=None with start == timeline_end → ERROR."""
    validator, temp_dir = _make_validator_with_fonts()
    
    config = CompositionConfig()
    timeline = Timeline()
    
    # Video: 10s
    video_track = VideoTrack()
    video_track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=10.0))
    timeline.add_video_track(video_track)
    
    # Audio: start=10s (== timeline_end=10s), duration=None
    audio_track = AudioTrack()
    audio_track.add_element(AudioElement(
        id="ae1", asset_id="bgm1", start_time=10.0, duration=None
    ))
    timeline.add_audio_track(audio_track)
    
    comp = Composition(id="test", name="Test", config=config, timeline=timeline)
    comp.add_asset(Asset(id="a1", type="image", path="a1.jpg"))
    comp.add_asset(Asset(id="bgm1", type="audio", path="bgm.mp3"))
    
    result = validator.validate(comp)
    
    assert not result.is_valid
    assert any("start_time" in e and "timeline duration" in e for e in result.errors)
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_duration_none_start_equals_timeline PASSED")


def test_duration_none_valid_resolution():
    """Test duration=None with start < timeline_end → VALID."""
    validator, temp_dir = _make_validator_with_fonts()
    
    config = CompositionConfig()
    timeline = Timeline()
    
    # Video: 10s
    video_track = VideoTrack()
    video_track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=10.0))
    timeline.add_video_track(video_track)
    
    # Audio: start=5s (< timeline_end=10s), duration=None
    audio_track = AudioTrack()
    audio_track.add_element(AudioElement(
        id="ae1", asset_id="bgm1", start_time=5.0, duration=None
    ))
    timeline.add_audio_track(audio_track)
    
    comp = Composition(id="test", name="Test", config=config, timeline=timeline)
    comp.add_asset(Asset(id="a1", type="image", path="a1.jpg"))
    comp.add_asset(Asset(id="bgm1", type="audio", path="bgm.mp3"))
    
    result = validator.validate(comp)
    
    assert result.is_valid, f"Should be valid, errors: {result.errors}"
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_duration_none_valid_resolution PASSED")


# === TRANSITION BOUNDARY NEGATIVE TESTS ===

def test_transition_equals_outgoing_duration():
    """Test transition == outgoing clip duration → ERROR."""
    validator, temp_dir = _make_validator_with_fonts()
    
    # Clip A: 1.0s, transition: 1.0s (== clip duration)
    clip1 = Clip(
        id="c1", asset_id="a1", start_time=0, duration=1.0,
        transition_out=Transition.create_fade(1.0)
    )
    clip2 = Clip(id="c2", asset_id="a2", start_time=0.0, duration=5.0)
    
    comp = _make_composition_with_video_track([clip1, clip2])
    result = validator.validate(comp)
    
    assert not result.is_valid
    assert any("outgoing clip duration" in e for e in result.errors)
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_transition_equals_outgoing_duration PASSED")


def test_transition_greater_than_outgoing_duration():
    """Test transition > outgoing clip duration → ERROR."""
    validator, temp_dir = _make_validator_with_fonts()
    
    # Clip A: 0.5s, transition: 0.8s (> clip duration)
    clip1 = Clip(
        id="c1", asset_id="a1", start_time=0, duration=0.5,
        transition_out=Transition.create_fade(0.8)
    )
    clip2 = Clip(id="c2", asset_id="a2", start_time=0.0, duration=5.0)
    
    comp = _make_composition_with_video_track([clip1, clip2])
    result = validator.validate(comp)
    
    assert not result.is_valid
    assert any("outgoing clip duration" in e for e in result.errors)
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_transition_greater_than_outgoing_duration PASSED")


def test_transition_equals_incoming_duration():
    """Test transition == incoming clip duration → ERROR."""
    validator, temp_dir = _make_validator_with_fonts()
    
    # Clip A: 5.0s, Clip B: 1.0s, transition: 1.0s (== incoming)
    clip1 = Clip(
        id="c1", asset_id="a1", start_time=0, duration=5.0,
        transition_out=Transition.create_fade(1.0)
    )
    clip2 = Clip(id="c2", asset_id="a2", start_time=4.0, duration=1.0)
    
    comp = _make_composition_with_video_track([clip1, clip2])
    result = validator.validate(comp)
    
    assert not result.is_valid
    assert any("incoming clip duration" in e for e in result.errors)
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_transition_equals_incoming_duration PASSED")


def test_transition_greater_than_incoming_duration():
    """Test transition > incoming clip duration → ERROR."""
    validator, temp_dir = _make_validator_with_fonts()
    
    # Clip A: 10.0s, Clip B: 0.5s, transition: 0.8s (> incoming)
    clip1 = Clip(
        id="c1", asset_id="a1", start_time=0, duration=10.0,
        transition_out=Transition.create_fade(0.8)
    )
    clip2 = Clip(id="c2", asset_id="a2", start_time=9.2, duration=0.5)
    
    comp = _make_composition_with_video_track([clip1, clip2])
    result = validator.validate(comp)
    
    assert not result.is_valid
    assert any("incoming clip duration" in e for e in result.errors)
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_transition_greater_than_incoming_duration PASSED")


def test_zero_duration_clip():
    """Test zero-duration clip → ERROR."""
    validator, temp_dir = _make_validator_with_fonts()
    
    clip1 = Clip(id="c1", asset_id="a1", start_time=0, duration=0.0)
    
    comp = _make_composition_with_video_track([clip1])
    result = validator.validate(comp)
    
    assert not result.is_valid
    assert any("duration must be positive" in e for e in result.errors)
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_zero_duration_clip PASSED")


# === OVERLAP NEGATIVE TESTS ===

def test_gap_between_clips():
    """Test gap between clips → VALID."""
    validator, temp_dir = _make_validator_with_fonts()
    
    # Clip A: 0-5s, Clip B: 7-12s (gap 2s)
    clip1 = Clip(id="c1", asset_id="a1", start_time=0, duration=5.0)
    clip2 = Clip(id="c2", asset_id="a2", start_time=7.0, duration=5.0)
    
    comp = _make_composition_with_video_track([clip1, clip2])
    result = validator.validate(comp)
    
    assert result.is_valid, f"Should be valid, errors: {result.errors}"
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_gap_between_clips PASSED")


def test_adjacent_clips():
    """Test adjacent clips (A.end == B.start) → VALID."""
    validator, temp_dir = _make_validator_with_fonts()
    
    # Clip A: 0-5s, Clip B: 5-10s (adjacent)
    clip1 = Clip(id="c1", asset_id="a1", start_time=0, duration=5.0)
    clip2 = Clip(id="c2", asset_id="a2", start_time=5.0, duration=5.0)
    
    comp = _make_composition_with_video_track([clip1, clip2])
    result = validator.validate(comp)
    
    assert result.is_valid, f"Should be valid, errors: {result.errors}"
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_adjacent_clips PASSED")


def test_floating_point_tolerance_boundary():
    """Test floating-point tolerance boundary."""
    validator, temp_dir = _make_validator_with_fonts()
    
    # Clip A: 0-5s, Clip B: 4s-9s (overlap 1s)
    # Transition: 1.0s (exact match)
    clip1 = Clip(
        id="c1", asset_id="a1", start_time=0, duration=5.0,
        transition_out=Transition.create_fade(1.0)
    )
    clip2 = Clip(id="c2", asset_id="a2", start_time=4.0, duration=5.0)
    
    comp = _make_composition_with_video_track([clip1, clip2])
    result = validator.validate(comp)
    
    assert result.is_valid, f"Should be valid, errors: {result.errors}"
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_floating_point_tolerance_boundary PASSED")


def test_floating_point_tolerance_exceeded():
    """Test floating-point tolerance exceeded → ERROR."""
    validator, temp_dir = _make_validator_with_fonts()
    
    # Clip A: 0-5s, Clip B: 3.998s-8.998s (overlap 1.002s)
    # Transition: 1.0s (difference 0.002s > tolerance 0.001s)
    clip1 = Clip(
        id="c1", asset_id="a1", start_time=0, duration=5.0,
        transition_out=Transition.create_fade(1.0)
    )
    clip2 = Clip(id="c2", asset_id="a2", start_time=3.998, duration=5.0)
    
    comp = _make_composition_with_video_track([clip1, clip2])
    result = validator.validate(comp)
    
    assert not result.is_valid
    assert any("mismatch" in e.lower() for e in result.errors)
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_floating_point_tolerance_exceeded PASSED")


def test_multiple_consecutive_clips_mixed_transitions():
    """Test multiple consecutive clips with mixed CUT and transitions."""
    validator, temp_dir = _make_validator_with_fonts()
    
    # Clip A: 0-5s, CUT to B
    # Clip B: 5-10s, dissolve(1s) to C
    # Clip C: 9-14s
    clip1 = Clip(
        id="c1", asset_id="a1", start_time=0, duration=5.0,
        transition_out=Transition.create_cut()
    )
    clip2 = Clip(
        id="c2", asset_id="a2", start_time=5.0, duration=5.0,
        transition_out=Transition.create_dissolve(1.0)
    )
    clip3 = Clip(id="c3", asset_id="a3", start_time=9.0, duration=5.0)
    
    comp = _make_composition_with_video_track([clip1, clip2, clip3])
    result = validator.validate(comp)
    
    assert result.is_valid, f"Should be valid, errors: {result.errors}"
    
    import shutil
    shutil.rmtree(temp_dir)
    
    print("✓ test_multiple_consecutive_clips_mixed_transitions PASSED")


def run_all():
    """Jalankan semua negative tests."""
    print("\n=== Negative Test Cases ===")
    
    # Font tests
    test_unknown_font_error()
    test_missing_font_resource()
    
    # duration=None tests
    test_duration_none_start_greater_than_timeline()
    test_duration_none_start_equals_timeline()
    test_duration_none_valid_resolution()
    
    # Transition boundary tests
    test_transition_equals_outgoing_duration()
    test_transition_greater_than_outgoing_duration()
    test_transition_equals_incoming_duration()
    test_transition_greater_than_incoming_duration()
    test_zero_duration_clip()
    
    # Overlap tests
    test_gap_between_clips()
    test_adjacent_clips()
    test_floating_point_tolerance_boundary()
    test_floating_point_tolerance_exceeded()
    test_multiple_consecutive_clips_mixed_transitions()
    
    print("All negative tests PASSED ✓\n")


if __name__ == "__main__":
    run_all()