"""Unit tests untuk Timeline."""

from core.composition.timeline import Timeline
from core.composition.video_track import VideoTrack
from core.composition.audio_track import AudioTrack
from core.composition.overlay_track import OverlayTrack
from core.composition.clip import Clip
from core.composition.audio_element import AudioElement
from core.composition.text_overlay import TextOverlay


def test_empty_timeline():
    """Test timeline kosong."""
    timeline = Timeline()
    assert timeline.total_duration == 0.0
    print("✓ test_empty_timeline PASSED")


def test_single_clip():
    """Test timeline dengan satu clip."""
    timeline = Timeline()
    track = VideoTrack()
    clip = Clip(id="c1", asset_id="a1", start_time=0, duration=5.0)
    track.add_clip(clip)
    timeline.add_video_track(track)
    
    assert timeline.total_duration == 5.0
    print("✓ test_single_clip PASSED")


def test_sequential_clips():
    """Test timeline dengan sequential clips."""
    timeline = Timeline()
    track = VideoTrack()
    
    clip1 = Clip(id="c1", asset_id="a1", start_time=0, duration=5.0)
    clip2 = Clip(id="c2", asset_id="a2", start_time=5.0, duration=5.0)
    clip3 = Clip(id="c3", asset_id="a3", start_time=10.0, duration=5.0)
    
    track.add_clip(clip1)
    track.add_clip(clip2)
    track.add_clip(clip3)
    timeline.add_video_track(track)
    
    assert timeline.total_duration == 15.0
    print("✓ test_sequential_clips PASSED")


def test_explicitly_positioned_clips():
    """Test timeline dengan clips yang di-position secara eksplisit."""
    timeline = Timeline()
    track = VideoTrack()
    
    # Clip A: 0-5s
    # Gap: 5-10s
    # Clip B: 10-15s
    clip1 = Clip(id="c1", asset_id="a1", start_time=0, duration=5.0)
    clip2 = Clip(id="c2", asset_id="a2", start_time=10.0, duration=5.0)
    
    track.add_clip(clip1)
    track.add_clip(clip2)
    timeline.add_video_track(track)
    
    assert timeline.total_duration == 15.0
    print("✓ test_explicitly_positioned_clips PASSED")


def test_total_duration_max_not_sum():
    """
    CORRECTION #2:
    Total duration = max(end_time), bukan sum.
    """
    timeline = Timeline()
    
    # Video track: 0-5s
    video_track = VideoTrack()
    video_track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=5.0))
    timeline.add_video_track(video_track)
    
    # Audio track: 0-10s (lebih panjang)
    audio_track = AudioTrack()
    audio_track.add_element(AudioElement(
        id="ae1", asset_id="bgm", start_time=0, duration=10.0
    ))
    timeline.add_audio_track(audio_track)
    
    # Total duration harus 10s (max), bukan 15s (sum)
    assert timeline.total_duration == 10.0
    print("✓ test_total_duration_max_not_sum PASSED")


def test_timeline_serialization():
    """Test timeline serialization."""
    timeline = Timeline()
    track = VideoTrack()
    track.add_clip(Clip(id="c1", asset_id="a1", start_time=0, duration=5.0))
    timeline.add_video_track(track)
    
    data = timeline.to_dict()
    restored = Timeline.from_dict(data)
    
    assert len(restored.video_tracks) == 1
    assert len(restored.video_tracks[0].clips) == 1
    assert restored.total_duration == 5.0
    print("✓ test_timeline_serialization PASSED")


def run_all():
    """Jalankan semua tests."""
    print("\n=== Timeline Tests ===")
    test_empty_timeline()
    test_single_clip()
    test_sequential_clips()
    test_explicitly_positioned_clips()
    test_total_duration_max_not_sum()
    test_timeline_serialization()
    print("All timeline tests PASSED ✓\n")


if __name__ == "__main__":
    run_all()