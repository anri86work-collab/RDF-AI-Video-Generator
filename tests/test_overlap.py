"""
Unit tests untuk overlap validation.

CORRECTION #1:
- Unintentional overlap → ERROR
- Transition-defined overlap → VALID
"""

from core.composition.composition import Composition, Asset
from core.composition.composition_config import CompositionConfig
from core.composition.timeline import Timeline
from core.composition.video_track import VideoTrack
from core.composition.clip import Clip
from core.composition.transition import Transition
from core.composition.composition_validator import CompositionValidator


def _make_composition_with_clips(clips):
    """Helper untuk buat composition dengan clips."""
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
    
    # Add assets
    for clip in clips:
        comp.add_asset(Asset(id=clip.asset_id, type="image", path=f"{clip.asset_id}.jpg"))
    
    return comp


def test_no_overlap_valid():
    """Test clips tanpa overlap → VALID."""
    clip1 = Clip(id="c1", asset_id="a1", start_time=0, duration=5.0)
    clip2 = Clip(id="c2", asset_id="a2", start_time=5.0, duration=5.0)
    
    comp = _make_composition_with_clips([clip1, clip2])
    validator = CompositionValidator()
    result = validator.validate(comp)
    
    assert result.is_valid, f"Should be valid, errors: {result.errors}"
    print("✓ test_no_overlap_valid PASSED")


def test_accidental_overlap_error():
    """
    CORRECTION #1:
    Unintentional overlap tanpa transition → ERROR.
    """
    # Clip 1: 0-5s
    # Clip 2: 4-9s (overlap 1s tanpa transition)
    clip1 = Clip(id="c1", asset_id="a1", start_time=0, duration=5.0)
    clip2 = Clip(id="c2", asset_id="a2", start_time=4.0, duration=5.0)
    
    comp = _make_composition_with_clips([clip1, clip2])
    validator = CompositionValidator()
    result = validator.validate(comp)
    
    assert not result.is_valid, "Should be invalid due to unintentional overlap"
    assert any("overlap" in e.lower() for e in result.errors)
    print("✓ test_accidental_overlap_error PASSED")


def test_transition_defined_overlap_valid():
    """
    CORRECTION #1:
    Overlap yang dijelaskan oleh transition → VALID.
    """
    # Clip 1: 0-5s, transition_out = 1s fade
    # Clip 2: 4-9s (overlap 1s, explained by transition)
    clip1 = Clip(
        id="c1",
        asset_id="a1",
        start_time=0,
        duration=5.0,
        transition_out=Transition.create_fade(1.0)
    )
    clip2 = Clip(id="c2", asset_id="a2", start_time=4.0, duration=5.0)
    
    comp = _make_composition_with_clips([clip1, clip2])
    validator = CompositionValidator()
    result = validator.validate(comp)
    
    assert result.is_valid, f"Should be valid, errors: {result.errors}"
    print("✓ test_transition_defined_overlap_valid PASSED")


def test_transition_mismatch_error():
    """Test transition duration tidak match dengan overlap."""
    # Clip 1: 0-5s, transition_out = 2s fade
    # Clip 2: 4-9s (overlap 1s, tapi transition bilang 2s → mismatch)
    clip1 = Clip(
        id="c1",
        asset_id="a1",
        start_time=0,
        duration=5.0,
        transition_out=Transition.create_fade(2.0)
    )
    clip2 = Clip(id="c2", asset_id="a2", start_time=4.0, duration=5.0)
    
    comp = _make_composition_with_clips([clip1, clip2])
    validator = CompositionValidator()
    result = validator.validate(comp)
    
    assert not result.is_valid, "Should be invalid due to transition mismatch"
    assert any("mismatch" in e.lower() for e in result.errors)
    print("✓ test_transition_mismatch_error PASSED")


def test_multiple_clips_with_transitions():
    """Test multiple clips dengan transitions."""
    clip1 = Clip(
        id="c1", asset_id="a1", start_time=0, duration=5.0,
        transition_out=Transition.create_dissolve(1.0)
    )
    clip2 = Clip(
        id="c2", asset_id="a2", start_time=4.0, duration=5.0,
        transition_out=Transition.create_fade(1.0)
    )
    clip3 = Clip(id="c3", asset_id="a3", start_time=8.0, duration=5.0)
    
    comp = _make_composition_with_clips([clip1, clip2, clip3])
    validator = CompositionValidator()
    result = validator.validate(comp)
    
    assert result.is_valid, f"Should be valid, errors: {result.errors}"
    print("✓ test_multiple_clips_with_transitions PASSED")


def test_cut_zero_overlap():
    """Test CUT transition (zero overlap)."""
    clip1 = Clip(
        id="c1", asset_id="a1", start_time=0, duration=5.0,
        transition_out=Transition.create_cut()
    )
    clip2 = Clip(id="c2", asset_id="a2", start_time=5.0, duration=5.0)
    
    comp = _make_composition_with_clips([clip1, clip2])
    validator = CompositionValidator()
    result = validator.validate(comp)
    
    assert result.is_valid, f"Should be valid, errors: {result.errors}"
    print("✓ test_cut_zero_overlap PASSED")


def run_all():
    """Jalankan semua tests."""
    print("\n=== Overlap Validation Tests ===")
    test_no_overlap_valid()
    test_accidental_overlap_error()
    test_transition_defined_overlap_valid()
    test_transition_mismatch_error()
    test_multiple_clips_with_transitions()
    test_cut_zero_overlap()
    print("All overlap tests PASSED ✓\n")


if __name__ == "__main__":
    run_all()