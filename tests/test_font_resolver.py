"""Unit tests untuk FontResolver."""

import os
import tempfile
from core.composition.font_resolver import FontResolver, FontNotFoundError, ResolvedFont


def test_resolve_valid_font():
    """Test resolve font yang ada."""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create dummy font file
        font_path = os.path.join(temp_dir, "Arial.ttf")
        with open(font_path, 'w') as f:
            f.write("dummy")
        
        resolver = FontResolver(fonts_dir=temp_dir)
        resolved = resolver.resolve("Arial")
        
        assert resolved.name == "Arial"
        assert resolved.path == font_path
        assert os.path.exists(resolved.path)
    
    print("✓ test_resolve_valid_font PASSED")


def test_resolve_missing_font():
    """Test resolve font yang tidak ada."""
    with tempfile.TemporaryDirectory() as temp_dir:
        resolver = FontResolver(fonts_dir=temp_dir)
        
        try:
            resolver.resolve("NonExistentFont")
            assert False, "Should raise FontNotFoundError"
        except FontNotFoundError as e:
            assert "NonExistentFont" in str(e)
    
    print("✓ test_resolve_missing_font PASSED")


def test_resolve_missing_directory():
    """Test resolve dengan directory yang tidak ada."""
    resolver = FontResolver(fonts_dir="/nonexistent/path")
    
    try:
        resolver.resolve("Arial")
        assert False, "Should raise FontNotFoundError"
    except FontNotFoundError as e:
        assert "does not exist" in str(e)
    
    print("✓ test_resolve_missing_directory PASSED")


def test_resolve_empty_font_name():
    """Test resolve dengan font name kosong."""
    with tempfile.TemporaryDirectory() as temp_dir:
        resolver = FontResolver(fonts_dir=temp_dir)
        
        try:
            resolver.resolve("")
            assert False, "Should raise FontNotFoundError"
        except FontNotFoundError as e:
            assert "empty" in str(e).lower()
    
    print("✓ test_resolve_empty_font_name PASSED")


def test_is_available():
    """Test is_available method."""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create dummy font
        font_path = os.path.join(temp_dir, "Arial.ttf")
        with open(font_path, 'w') as f:
            f.write("dummy")
        
        resolver = FontResolver(fonts_dir=temp_dir)
        
        assert resolver.is_available("Arial")
        assert not resolver.is_available("NonExistent")
    
    print("✓ test_is_available PASSED")


def test_multiple_extensions():
    """Test resolve dengan berbagai ekstensi."""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Create fonts with different extensions
        for ext in ['.ttf', '.otf', '.woff']:
            font_path = os.path.join(temp_dir, f"Font{ext}")
            with open(font_path, 'w') as f:
                f.write("dummy")
        
        resolver = FontResolver(fonts_dir=temp_dir)
        
        # Should find first matching extension
        resolved = resolver.resolve("Font")
        assert resolved.name == "Font"
        assert resolved.path.endswith('.ttf')  # First in search order
    
    print("✓ test_multiple_extensions PASSED")


def test_resolved_font_serialization():
    """Test ResolvedFont serialization."""
    resolved = ResolvedFont(name="Arial", path="/path/to/arial.ttf")
    data = resolved.to_dict()
    
    assert data['name'] == "Arial"
    assert data['path'] == "/path/to/arial.ttf"
    
    print("✓ test_resolved_font_serialization PASSED")


def run_all():
    """Jalankan semua tests."""
    print("\n=== Font Resolver Tests ===")
    test_resolve_valid_font()
    test_resolve_missing_font()
    test_resolve_missing_directory()
    test_resolve_empty_font_name()
    test_is_available()
    test_multiple_extensions()
    test_resolved_font_serialization()
    print("All font resolver tests PASSED ✓\n")


if __name__ == "__main__":
    run_all()