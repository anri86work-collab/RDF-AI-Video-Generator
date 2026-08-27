"""Unit tests untuk AudioElement dan AudioTrack."""

from core.composition.audio_element import AudioElement, AudioRole
from core.composition.audio_track import AudioTrack


def test_valid_audio_element():
    """Test audio element valid."""
    elem = AudioElement(
        id="ae1",
        asset_id="bgm1",
        start_time=0,
        duration=10.0,
        volume=0.8
    )
    errors = elem.validate()
    assert len(errors) == 0
    print("✓ test_valid_audio_element PASSED")


def test_volume_range_validation():
    """Test volume range validation."""
    # Valid
    elem = AudioElement(id="ae1", asset_id="bgm1", start_time=0, volume=1.5)
    errors = elem.validate()
    assert len(errors) == 0
    
    # Invalid: too high
    elem = AudioElement(id="ae2", asset_id="bgm1", start_time=0, volume=3.0)
    errors = elem.validate()
    assert len(errors) > 0
    
    # Invalid: negative
    elem = AudioElement(id="ae3", asset_id="bgm1", start_time=0, volume=-0.5)
    errors = elem.validate()
    assert len(errors) > 0
    
    print("✓ test_volume_range_validation PASSED")


def test_fade_duration_validation():
    """Test fade duration validation."""
    elem = AudioElement(
        id="ae1", asset_id="bgm1", start_time=0,
        duration=10.0, fade_in=2.0, fade_out=2.0
    )
    errors = elem.validate()
    assert len(errors) == 0
    
    # Invalid: negative fade
    elem = AudioElement(
        id="ae2", asset_id="bgm1", start_time=0,
        duration=10.0, fade_in=-1.0
    )
    errors = elem.validate()
    assert len(errors) > 0
    
    print("✓ test_fade_duration_validation PASSED")


def test_duration_none_resolution_semantics():
    """
    CORRECTION #5:
    duration=None valid di model, tidak resolve ke float('inf').
    """
    elem = AudioElement(
        id="ae1", asset_id="bgm1", start_time=0, duration=None
    )
    
    assert not elem.has_concrete_duration
    
    # Serialization harus preserve None
    data = elem.to_dict()
    assert data['duration'] is None
    
    # Deserialization harus preserve None
    restored = AudioElement.from_dict(data)
    assert restored.duration is None
    
    # Validation harus pass (None valid di model layer)
    errors = elem.validate()
    assert len(errors) == 0
    
    print("✓ test_duration_none_resolution_semantics PASSED")


def test_audio_track_end_time():
    """Test audio track end time calculation."""
    track = AudioTrack()
    
    # Element dengan duration konkret
    elem1 = AudioElement(id="ae1", asset_id="bgm1", start_time=0, duration=10.0)
    elem2 = AudioElement(id="ae2", asset_id="bgm2", start_time=5.0, duration=8.0)
    
    track.add_element(elem1)
    track.add_element(elem2)
    
    # End time = max(10, 13) = 13
    assert track.end_time == 13.0
    
    print("✓ test_audio_track_end_time PASSED")


def test_audio_track_with_none_duration():
    """Test audio track dengan element duration=None."""
    track = AudioTrack()
    
    elem1 = AudioElement(id="ae1", asset_id="bgm1", start_time=0, duration=None)
    elem2 = AudioElement(id="ae2", asset_id="bgm2", start_time=5.0, duration=8.0)
    
    track.add_element(elem1)
    track.add_element(elem2)
    
    # Element dengan None tidak dihitung di end_time
    # End time = 13 (dari elem2)
    assert track.end_time == 13.0
    
    print("✓ test_audio_track_with_none_duration PASSED")


def test_audio_role():
    """Test audio role."""
    elem = AudioElement(id="ae1", asset_id="bgm1", start_time=0, role=AudioRole.BGM)
    assert elem.role == AudioRole.BGM
    
    data = elem.to_dict()
    assert data['role'] == 'bgm'
    
    restored = AudioElement.from_dict(data)
    assert restored.role == AudioRole.BGM
    
    print("✓ test_audio_role PASSED")


def run_all():
    """Jalankan semua tests."""
    print("\n=== Audio Tests ===")
    test_valid_audio_element()
    test_volume_range_validation()
    test_fade_duration_validation()
    test_duration_none_resolution_semantics()
    test_audio_track_end_time()
    test_audio_track_with_none_duration()
    test_audio_role()
    print("All audio tests PASSED ✓\n")


if __name__ == "__main__":
    run_all()