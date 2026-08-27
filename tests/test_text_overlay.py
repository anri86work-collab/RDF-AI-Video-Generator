"""Unit tests untuk TextOverlay."""

from core.composition.text_overlay import TextOverlay, TextPosition


def test_valid_text_overlay():
    """Test text overlay valid."""
    overlay = TextOverlay(
        id="t1",
        text="Hello World",
        start_time=0,
        duration=5.0
    )
    errors = overlay.validate()
    assert len(errors) == 0
    print("✓ test_valid_text_overlay PASSED")


def test_timing_validation():
    """Test timing validation."""
    # Invalid: negative duration
    overlay = TextOverlay(id="t1", text="Hello", start_time=0, duration=-1.0)
    errors = overlay.validate()
    assert len(errors) > 0
    
    # Invalid: negative start_time
    overlay = TextOverlay(id="t2", text="Hello", start_time=-1.0, duration=5.0)
    errors = overlay.validate()
    assert len(errors) > 0
    
    print("✓ test_timing_validation PASSED")


def test_position_validation():
    """Test position validation."""
    overlay = TextOverlay(
        id="t1",
        text="Hello",
        position=TextPosition.BOTTOM_CENTER,
        start_time=0,
        duration=5.0
    )
    errors = overlay.validate()
    assert len(errors) == 0
    
    # Serialization
    data = overlay.to_dict()
    assert data['position'] == 'bottom_center'
    
    # Deserialization
    restored = TextOverlay.from_dict(data)
    assert restored.position == TextPosition.BOTTOM_CENTER
    
    print("✓ test_position_validation PASSED")


def test_font_reference_validation():
    """
    CORRECTION #8:
    Font reference validation.
    """
    # Known font
    overlay = TextOverlay(
        id="t1", text="Hello", font="Arial",
        start_time=0, duration=5.0
    )
    errors = overlay.validate()
    assert len(errors) == 0
    
    # Unknown font — model validation pass, validator akan warning
    overlay = TextOverlay(
        id="t2", text="Hello", font="CustomFont123",
        start_time=0, duration=5.0
    )
    errors = overlay.validate()
    # Model validation pass (font string is string)
    assert len(errors) == 0
    
    print("✓ test_font_reference_validation PASSED")


def test_color_validation():
    """Test color format validation."""
    # Valid hex
    overlay = TextOverlay(
        id="t1", text="Hello", color="#FF0000",
        start_time=0, duration=5.0
    )
    errors = overlay.validate()
    assert len(errors) == 0
    
    # Invalid color
    overlay = TextOverlay(
        id="t2", text="Hello", color="red",
        start_time=0, duration=5.0
    )
    errors = overlay.validate()
    assert len(errors) > 0
    
    print("✓ test_color_validation PASSED")


def test_opacity_validation():
    """Test opacity validation."""
    # Valid
    overlay = TextOverlay(
        id="t1", text="Hello", opacity=0.5,
        start_time=0, duration=5.0
    )
    errors = overlay.validate()
    assert len(errors) == 0
    
    # Invalid: > 1
    overlay = TextOverlay(
        id="t2", text="Hello", opacity=1.5,
        start_time=0, duration=5.0
    )
    errors = overlay.validate()
    assert len(errors) > 0
    
    print("✓ test_opacity_validation PASSED")


def test_empty_text():
    """Test empty text."""
    overlay = TextOverlay(id="t1", text="", start_time=0, duration=5.0)
    errors = overlay.validate()
    assert len(errors) > 0
    print("✓ test_empty_text PASSED")


def run_all():
    """Jalankan semua tests."""
    print("\n=== Text Overlay Tests ===")
    test_valid_text_overlay()
    test_timing_validation()
    test_position_validation()
    test_font_reference_validation()
    test_color_validation()
    test_opacity_validation()
    test_empty_text()
    print("All text overlay tests PASSED ✓\n")


if __name__ == "__main__":
    run_all()