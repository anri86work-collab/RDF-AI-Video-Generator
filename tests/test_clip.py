"""Unit tests untuk Clip."""

from core.composition.clip import Clip
from core.composition.transition import Transition


def test_positive_duration():
    """Test clip dengan duration positif."""
    clip = Clip(id="c1", asset_id="a1", start_time=0, duration=5.0)
    errors = clip.validate()
    assert len(errors) == 0
    print("✓ test_positive_duration PASSED")


def test_invalid_duration():
    """Test clip dengan duration invalid."""
    clip = Clip(id="c1", asset_id="a1", start_time=0, duration=-1.0)
    errors = clip.validate()
    assert len(errors) > 0
    print("✓ test_invalid_duration PASSED")


def test_zero_duration():
    """Test clip dengan duration zero."""
    clip = Clip(id="c1", asset_id="a1", start_time=0, duration=0.0)
    errors = clip.validate()
    assert len(errors) > 0
    print("✓ test_zero_duration PASSED")


def test_start_end_calculation():
    """Test start/end time calculation."""
    clip = Clip(id="c1", asset_id="a1", start_time=5.0, duration=3.0)
    assert clip.end_time == 8.0
    print("✓ test_start_end_calculation PASSED")


def test_clip_with_transition():
    """Test clip dengan transition_out."""
    clip = Clip(
        id="c1",
        asset_id="a1",
        start_time=0,
        duration=5.0,
        transition_out=Transition.create_fade(1.0)
    )
    errors = clip.validate()
    assert len(errors) == 0
    print("✓ test_clip_with_transition PASSED")


def test_clip_serialization():
    """Test clip serialization."""
    clip = Clip(
        id="c1",
        asset_id="a1",
        start_time=0,
        duration=5.0,
        effects={'ken_burns': {'zoom': 'in'}}
    )
    
    data = clip.to_dict()
    restored = Clip.from_dict(data)
    
    assert restored.id == clip.id
    assert restored.start_time == clip.start_time
    assert restored.duration == clip.duration
    assert restored.effects == clip.effects
    print("✓ test_clip_serialization PASSED")


def test_missing_asset_id():
    """Test clip tanpa asset_id."""
    clip = Clip(id="c1", asset_id="", start_time=0, duration=5.0)
    errors = clip.validate()
    assert len(errors) > 0
    print("✓ test_missing_asset_id PASSED")


def run_all():
    """Jalankan semua tests."""
    print("\n=== Clip Tests ===")
    test_positive_duration()
    test_invalid_duration()
    test_zero_duration()
    test_start_end_calculation()
    test_clip_with_transition()
    test_clip_serialization()
    test_missing_asset_id()
    print("All clip tests PASSED ✓\n")


if __name__ == "__main__":
    run_all()