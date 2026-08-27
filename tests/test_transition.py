"""Unit tests untuk Transition."""

from core.composition.transition import Transition, TransitionType


def test_valid_duration():
    """Test transition dengan duration valid."""
    t = Transition.create_fade(1.0)
    errors = t.validate()
    assert len(errors) == 0
    print("✓ test_valid_duration PASSED")


def test_zero_duration_cut():
    """Test CUT dengan zero duration."""
    t = Transition.create_cut()
    assert t.is_cut
    assert t.duration == 0.0
    errors = t.validate()
    assert len(errors) == 0
    print("✓ test_zero_duration_cut PASSED")


def test_invalid_transition_duration():
    """Test transition dengan duration invalid."""
    t = Transition(id="t1", type=TransitionType.FADE, duration=-1.0)
    errors = t.validate()
    assert len(errors) > 0
    print("✓ test_invalid_transition_duration PASSED")


def test_cut_not_xfade():
    """
    CORRECTION #4:
    CUT bukan xfade operation.
    """
    cut = Transition.create_cut()
    fade = Transition.create_fade(1.0)
    
    assert cut.is_cut
    assert not cut.is_xfade
    
    assert not fade.is_cut
    assert fade.is_xfade
    print("✓ test_cut_not_xfade PASSED")


def test_transition_boundary_semantic():
    """
    CORRECTION #3:
    Transition secara semantik adalah boundary antara clips.
    """
    t = Transition.create_dissolve(1.0)
    assert t.type == TransitionType.DISSOLVE
    assert t.duration == 1.0
    print("✓ test_transition_boundary_semantic PASSED")


def test_transition_serialization():
    """Test transition serialization."""
    t = Transition.create_fade(1.5)
    data = t.to_dict()
    restored = Transition.from_dict(data)
    
    assert restored.id == t.id
    assert restored.type == t.type
    assert restored.duration == t.duration
    print("✓ test_transition_serialization PASSED")


def test_fade_requires_positive_duration():
    """Test fade harus positive duration."""
    try:
        Transition.create_fade(0.0)
        assert False, "Should raise ValueError"
    except ValueError:
        pass
    print("✓ test_fade_requires_positive_duration PASSED")


def run_all():
    """Jalankan semua tests."""
    print("\n=== Transition Tests ===")
    test_valid_duration()
    test_zero_duration_cut()
    test_invalid_transition_duration()
    test_cut_not_xfade()
    test_transition_boundary_semantic()
    test_transition_serialization()
    test_fade_requires_positive_duration()
    print("All transition tests PASSED ✓\n")


if __name__ == "__main__":
    run_all()