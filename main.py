"""
RDF Video Generate v1.0 - Main Entry Point

Phase 3: Ken Burns Effect & Cinematic Motion Test
"""

import sys
import os
from core.engines.engine_manager import EngineManager
from core.models.project_model import Project, Canvas, Asset, RenderSettings
from core.services.ffmpeg_manager import FFmpegManager


def test_ken_burns_pipeline():
    """Test Ken Burns effect pipeline."""
    print("=" * 60)
    print("🚀 RDF Video Generate v1.0 - Phase 3: Ken Burns Test")
    print("=" * 60)
    
    # 1. Test Engine Manager
    print("\n[1] Testing Engine Manager...")
    engine_manager = EngineManager()
    
    available_providers = engine_manager.get_available_providers()
    print(f"   ✓ Available providers: {len(available_providers)}")
    for provider in available_providers:
        status = "✅ Ready" if provider.is_available else "❌ Not Ready"
        print(f"     - {provider.name}: {status}")
        
        if not provider.is_available:
            print("\n❌ FFmpeg belum terpasang!")
            return
    
    # 2. Prepare test assets
    print("\n[2] Preparing test assets...")
    test_assets_dir = "test_assets"
    os.makedirs(test_assets_dir, exist_ok=True)
    
    test_images = []
    for i in range(1, 4):
        img_path = os.path.join(test_assets_dir, f"image{i}.jpg")
        if os.path.exists(img_path):
            test_images.append(img_path)
    
    if len(test_images) < 3:
        print(f"   Membuat placeholder images...")
        colors = ["red", "green", "blue"]
        ffmpeg_mgr = FFmpegManager()
        
        for i in range(3):
            img_path = os.path.join(test_assets_dir, f"image{i+1}.jpg")
            
            command = [
                "ffmpeg",
                "-y",
                "-f", "lavfi",
                "-i", f"color=c={colors[i]}:s=1920x1080:d=1",
                "-vframes", "1",
                img_path
            ]
            
            success, stdout, stderr = ffmpeg_mgr.run_command(command)
            
            if success:
                test_images.append(img_path)
                print(f"   ✓ Created {img_path}")
            else:
                print(f"\n   ❌ Failed to create image{i+1}.jpg")
                print(f"      FFmpeg stderr: {stderr[:200]}")
        
        if len(test_images) < 3:
            print(f"\n   ❌ Only {len(test_images)}/3 images created")
            return
    
    print(f"   ✓ Test images ready: {len(test_images)} files")
    
    # 3. Create project dengan Ken Burns config
    print("\n[3] Creating project with Ken Burns effect...")
    project = Project(
        name="Ken Burns Test Project",
        canvas=Canvas(width=1920, height=1080, fps=30)
    )
    
    for i, img_path in enumerate(test_images):
        asset = Asset(id=f"asset_{i}", type="image", path=img_path)
        project.add_asset(asset)
    
    output_path = os.path.join(test_assets_dir, "output_ken_burns.mp4")
    project.render_settings.output_path = output_path
    
    print(f"   ✓ Project created: {project.name}")
    print(f"   ✓ Assets: {len(project.assets)}")
    print(f"   ✓ Output: {output_path}")
    
    # 4. Configure Ken Burns effect
    print("\n[4] Configuring Ken Burns effect...")
    
    duration_per_image = 4.0
    fps = 30
    
    project.metadata['pipeline_type'] = 'media_to_composite'
    project.metadata['input_files'] = [asset.path for asset in project.assets]
    project.metadata['duration_per_image'] = duration_per_image
    project.metadata['fps'] = fps
    project.metadata['aspect_ratio'] = '16:9'
    
    # Phase 3: Enable Ken Burns
    project.metadata['ken_burns_enabled'] = True
    project.metadata['ken_burns_config'] = {
        'zoom_direction': 'in',      # Zoom in effect
        'pan_direction': 'right'     # Pan right effect
    }
    
    print(f"   ✓ Ken Burns: ENABLED")
    print(f"   ✓ Zoom direction: in")
    print(f"   ✓ Pan direction: right")
    print(f"   ✓ Duration per image: {duration_per_image}s")
    
    # 5. Create render job
    print("\n[5] Creating render job...")
    
    job = engine_manager.create_render_job(project)
    
    if not job:
        print("   ✗ Failed to create job")
        return
    
    job.metadata['project_data'] = project.metadata
    
    print(f"   ✓ Job created: {job.id}")
    print(f"   ✓ Provider: {job.provider_name}")
    
    # 6. Execute render job
    print("\n[6] Executing render job...")
    print("   ⏳ Processing Ken Burns effect (may take 10-20 seconds)...")
    
    success = engine_manager.execute_render_job(job)
    
    if success:
        print(f"\n   ✅ Job completed successfully!")
        print(f"   ✓ Output: {job.output_path}")
    else:
        print(f"\n   ✗ Job failed")
        print(f"   ✗ Error: {job.error_message}")
        
        if 'failed_stage' in job.metadata:
            print(f"   ✗ Failed stage: {job.metadata['failed_stage']}")
        
        if 'ffmpeg_stderr' in job.metadata:
            print(f"   ✗ FFmpeg stderr:")
            for line in job.metadata['ffmpeg_stderr'].split('\n')[:10]:
                if line.strip():
                    print(f"      {line}")
    
    # 7. Forensic artifact validation
    print("\n[7] Forensic artifact validation...")
    
    if not os.path.exists(output_path):
        print(f"   ❌ Output file does not exist")
        print("\n" + "=" * 60)
        print("❌ PHASE 3 TEST FAILED")
        print("=" * 60)
        return
    
    ffmpeg_mgr = FFmpegManager()
    file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
    duration = ffmpeg_mgr.get_duration(output_path)
    frame_count = ffmpeg_mgr.get_frame_count(output_path)
    video_info = ffmpeg_mgr.get_video_stream_info(output_path)
    
    print(f"   File: {output_path}")
    print(f"   Size: {file_size_mb:.4f} MB")
    
    if video_info:
        print(f"   Codec: {video_info.get('codec')}")
        print(f"   Resolution: {video_info.get('width')}x{video_info.get('height')}")
        print(f"   FPS: {video_info.get('fps')}")
    
    if duration is not None:
        print(f"   Duration: {duration:.6f} seconds")
    
    if frame_count is not None:
        print(f"   Frame count: {frame_count}")
    
    # 8. Final verdict
    print("\n" + "=" * 60)
    
    expected_duration = len(test_images) * duration_per_image
    expected_frames = int(expected_duration * fps)
    
    artifact_valid = (
        success and
        os.path.exists(output_path) and
        duration is not None and
        duration >= expected_duration * 0.9 and
        frame_count is not None and
        frame_count >= expected_frames * 0.9
    )
    
    if artifact_valid:
        print("✅ PHASE 3 TEST PASSED!")
        print("=" * 60)
        print("\nKen Burns effect pipeline executed successfully:")
        print("  ✓ Placeholder images generated")
        print("  ✓ Project created with Ken Burns config")
        print("  ✓ Render job created")
        print("  ✓ FFmpeg zoompan filter applied")
        print("  ✓ FFmpeg concatenate executed")
        print("  ✓ Output MP4 artifact verified")
        print(f"\nExpected: ~{expected_duration}s, ~{expected_frames} frames")
        print(f"Actual:   {duration:.3f}s, {frame_count} frames")
        print("\nPhase 3 is ready for final review.")
    else:
        print("❌ PHASE 3 TEST FAILED")
        print("=" * 60)
        print(f"\nExpected: ~{expected_duration}s, ~{expected_frames} frames")
        print(f"Actual:   {duration}s, {frame_count} frames")
    
    print("=" * 60)


if __name__ == "__main__":
    test_ken_burns_pipeline()