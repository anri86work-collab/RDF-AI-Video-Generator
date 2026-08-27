"""
Regression tests — memastikan Phase 4A tidak merusak Phase 1-3.
"""

import os
import sys


def test_phase1_foundation():
    """Regression test: Phase 1 Foundation."""
    try:
        from core.engines.engine_manager import EngineManager
        from core.models.project_model import Project, Canvas
        
        engine_manager = EngineManager()
        providers = engine_manager.get_available_providers()
        assert len(providers) >= 1
        
        project = Project(name="Test", canvas=Canvas())
        assert project.name == "Test"
        
        print("✓ Phase 1 Foundation: PASS")
        return True
    except Exception as e:
        print(f"✗ Phase 1 Foundation: FAIL - {e}")
        return False


def test_phase2_media_processing():
    """Regression test: Phase 2 Media Processing."""
    try:
        from core.services.ffmpeg_manager import FFmpegManager
        from core.utils.aspect_ratio import AspectRatio
        
        ffmpeg_mgr = FFmpegManager()
        # is_ready() harus callable
        _ = ffmpeg_mgr.is_ready()
        
        # AspectRatio harus berfungsi
        width, height = AspectRatio.get_resolution("16:9")
        assert width == 1920
        assert height == 1080
        
        print("✓ Phase 2 Media Processing: PASS")
        return True
    except Exception as e:
        print(f"✗ Phase 2 Media Processing: FAIL - {e}")
        return False


def test_phase3_procedural_motion():
    """Regression test: Phase 3 Procedural Motion."""
    try:
        from core.engines.providers.ffmpeg_provider import FFmpegProvider
        
        provider = FFmpegProvider()
        assert provider.get_provider_name() == "FFmpeg"
        
        # Ken Burns filter harus bisa di-build
        filter_expr = provider._build_ken_burns_filter(
            width=1920, height=1080, duration=4.0,
            zoom_direction="in", pan_direction="right", fps=30
        )
        assert "zoompan" in filter_expr
        
        print("✓ Phase 3 Procedural Motion: PASS")
        return True
    except Exception as e:
        print(f"✗ Phase 3 Procedural Motion: FAIL - {e}")
        return False


def run_all():
    """Jalankan semua regression tests."""
    print("\n=== Phase 1-3 Regression Tests ===")
    
    results = []
    results.append(test_phase1_foundation())
    results.append(test_phase2_media_processing())
    results.append(test_phase3_procedural_motion())
    
    if all(results):
        print("\n✅ All regression tests PASSED")
        return True
    else:
        print("\n❌ Some regression tests FAILED")
        return False


if __name__ == "__main__":
    success = run_all()
    sys.exit(0 if success else 1)