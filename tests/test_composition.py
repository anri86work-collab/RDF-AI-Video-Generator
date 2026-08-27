"""Unit tests untuk Composition model."""

import os
import json
import tempfile
from core.composition.composition import Composition, Asset
from core.composition.composition_config import CompositionConfig


def test_valid_composition_creation():
    """Test membuat composition valid."""
    config = CompositionConfig()
    from core.composition.timeline import Timeline
    timeline = Timeline()
    
    comp = Composition(
        id="test_comp",
        name="Test Composition",
        config=config,
        timeline=timeline
    )
    
    assert comp.id == "test_comp"
    assert comp.name == "Test Composition"
    assert comp.config.width == 1920
    print("✓ test_valid_composition_creation PASSED")


def test_composition_with_assets():
    """Test composition dengan assets."""
    config = CompositionConfig()
    from core.composition.timeline import Timeline
    timeline = Timeline()
    
    comp = Composition(
        id="test_comp",
        name="Test",
        config=config,
        timeline=timeline
    )
    
    asset = Asset(id="img1", type="image", path="test.jpg")
    comp.add_asset(asset)
    
    retrieved = comp.get_asset("img1")
    assert retrieved is not None
    assert retrieved.path == "test.jpg"
    print("✓ test_composition_with_assets PASSED")


def test_composition_serialization():
    """Test serialization/deserialization."""
    config = CompositionConfig(width=1280, height=720, fps=24)
    from core.composition.timeline import Timeline
    timeline = Timeline()
    
    comp = Composition(
        id="test_comp",
        name="Test",
        config=config,
        timeline=timeline
    )
    
    comp.add_asset(Asset(id="a1", type="image", path="test.jpg"))
    
    # Serialize
    data = comp.to_dict()
    
    # Deserialize
    restored = Composition.from_dict(data)
    
    assert restored.id == comp.id
    assert restored.name == comp.name
    assert restored.config.width == 1280
    assert restored.config.fps == 24
    assert len(restored.assets) == 1
    print("✓ test_composition_serialization PASSED")


def test_composition_save_load():
    """Test save/load ke file JSON."""
    config = CompositionConfig()
    from core.composition.timeline import Timeline
    timeline = Timeline()
    
    comp = Composition(
        id="test_comp",
        name="Test",
        config=config,
        timeline=timeline
    )
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_path = f.name
    
    try:
        # Save
        success = comp.save(temp_path)
        assert success
        
        # Load
        loaded = Composition.load(temp_path)
        assert loaded is not None
        assert loaded.id == comp.id
        assert loaded.name == comp.name
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
    
    print("✓ test_composition_save_load PASSED")


def test_invalid_composition_rejection():
    """Test composition invalid terdeteksi."""
    config = CompositionConfig(width=-100, height=1080)  # Invalid width
    from core.composition.timeline import Timeline
    timeline = Timeline()
    
    comp = Composition(
        id="test_comp",
        name="Test",
        config=config,
        timeline=timeline
    )
    
    errors = comp.validate()
    assert len(errors) > 0
    assert any("positive" in e.lower() for e in errors)
    print("✓ test_invalid_composition_rejection PASSED")


def run_all():
    """Jalankan semua tests."""
    print("\n=== Composition Model Tests ===")
    test_valid_composition_creation()
    test_composition_with_assets()
    test_composition_serialization()
    test_composition_save_load()
    test_invalid_composition_rejection()
    print("All composition tests PASSED ✓\n")


if __name__ == "__main__":
    run_all()