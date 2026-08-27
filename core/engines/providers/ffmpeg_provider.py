"""
FFmpeg Provider - Implementasi engine menggunakan FFmpeg.

Phase 3: Added Ken Burns effect and cinematic transitions.
- Zoom in/out
- Pan left/right/up/down
- Transitions: fade, dissolve, wipe
- Procedural motion (Level 2 transformation)
"""

import os
import tempfile
import shutil
from typing import List, Optional
from core.contracts.engine_interface import EngineInterface
from core.models.project_model import Project
from core.models.render_job_model import RenderJob
from core.services.ffmpeg_manager import FFmpegManager
from core.utils.aspect_ratio import AspectRatio


class FFmpegProvider(EngineInterface):
    """FFmpeg-based video engine provider."""
    
    def __init__(self):
        """Inisialisasi FFmpeg Provider."""
        self.ffmpeg_manager = FFmpegManager()
    
    def get_provider_name(self) -> str:
        """Nama provider."""
        return "FFmpeg"
    
    def get_supported_pipelines(self) -> List[str]:
        """Pipeline yang didukung."""
        return [
            "text_to_video",
            "image_to_video",
            "video_to_video",
            "media_to_composite"
        ]
    
    def is_available(self) -> bool:
        """Cek ketersediaan."""
        return self.ffmpeg_manager.is_ready()
    
    def validate_project(self, project: Project) -> bool:
        """Validasi project untuk FFmpeg."""
        if not project.clips and not project.assets:
            return False
        
        if not project.render_settings.output_path:
            return False
        
        return True
    
    def create_render_job(self, project: Project) -> RenderJob:
        """Buat render job dari project."""
        job = RenderJob(
            project_id=project.name,
            provider_name=self.get_provider_name(),
            output_path=project.render_settings.output_path
        )
        return job
    
    def execute_render_job(self, job: RenderJob) -> bool:
        """Eksekusi render job."""
        job.start()
        
        try:
            if 'project_data' not in job.metadata:
                error_msg = "No project data in job metadata"
                job.fail(error_msg)
                job.metadata['failed_stage'] = 'initialization'
                return False
            
            project_data = job.metadata['project_data']
            pipeline_type = project_data.get('pipeline_type', 'media_to_composite')
            
            if pipeline_type == 'media_to_composite':
                success = self._execute_merge_pipeline(job, project_data)
            elif pipeline_type == 'image_to_video':
                success = self._execute_image_to_video_pipeline(job, project_data)
            elif pipeline_type == 'text_to_video':
                success = self._execute_text_to_video_pipeline(job, project_data)
            else:
                error_msg = f"Unsupported pipeline type: {pipeline_type}"
                job.fail(error_msg)
                job.metadata['failed_stage'] = 'pipeline_selection'
                return False
            
            if success:
                validation_passed = self._validate_render_artifact(job, project_data)
                
                if validation_passed:
                    job.complete()
                    return True
                else:
                    error_msg = "Render artifact failed validation"
                    job.fail(error_msg)
                    job.metadata['failed_stage'] = 'artifact_validation'
                    return False
            else:
                return False
                
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            job.fail(error_msg)
            job.metadata['failed_stage'] = 'execution'
            return False
    
    def _build_ken_burns_filter(
        self, 
        width: int, 
        height: int, 
        duration: float, 
        zoom_direction: str = "in",
        pan_direction: str = "none",
        fps: int = 30
    ) -> str:
        """
        Phase 3: Build FFmpeg filter untuk Ken Burns effect.
        
        Args:
            width: Target width
            height: Target height
            duration: Duration dalam detik
            zoom_direction: "in" atau "out"
            pan_direction: "none", "left", "right", "up", "down"
            fps: Frame rate
            
        Returns:
            str: FFmpeg filter string
        """
        total_frames = int(duration * fps)
        
        # Zoom effect
        if zoom_direction == "in":
            # Zoom in: scale dari 1.0 ke 1.2 (20% zoom)
            zoom_expr = f"min(1+0.2*on/{total_frames},1.2)"
        elif zoom_direction == "out":
            # Zoom out: scale dari 1.2 ke 1.0
            zoom_expr = f"max(1.2-0.2*on/{total_frames},1.0)"
        else:
            zoom_expr = "1.0"
        
        # Pan effect
        if pan_direction == "left":
            x_expr = f"iw/2-(iw/zoom/2)-on*2"
            y_expr = f"ih/2-(ih/zoom/2)"
        elif pan_direction == "right":
            x_expr = f"iw/2-(iw/zoom/2)+on*2"
            y_expr = f"ih/2-(ih/zoom/2)"
        elif pan_direction == "up":
            x_expr = f"iw/2-(iw/zoom/2)"
            y_expr = f"ih/2-(ih/zoom/2)-on*2"
        elif pan_direction == "down":
            x_expr = f"iw/2-(iw/zoom/2)"
            y_expr = f"ih/2-(ih/zoom/2)+on*2"
        else:
            x_expr = f"iw/2-(iw/zoom/2)"
            y_expr = f"ih/2-(ih/zoom/2)"
        
        # Build zoompan filter
        zoompan_filter = (
            f"zoompan=z='{zoom_expr}'"
            f":x='{x_expr}'"
            f":y='{y_expr}'"
            f":d={total_frames}"
            f":s={width}x{height}"
            f":fps={fps}"
        )
        
        return zoompan_filter
    
    def _build_transition_filter(
        self,
        transition_type: str,
        duration: float,
        fps: int = 30
    ) -> str:
        """
        Phase 3: Build FFmpeg filter untuk transisi.
        
        Args:
            transition_type: "fade", "dissolve", "wipe_left", "wipe_right"
            duration: Duration transisi dalam detik
            fps: Frame rate
            
        Returns:
            str: FFmpeg filter string
        """
        frames = int(duration * fps)
        
        if transition_type == "fade":
            return f"fade=t=in:st=0:d={duration},fade=t=out:st={duration-0.5}:d=0.5"
        elif transition_type == "dissolve":
            return f"fade=t=in:st=0:d={duration}"
        elif transition_type.startswith("wipe_"):
            # Wipe transitions menggunakan overlay dengan alpha
            direction = transition_type.split("_")[1]
            return f"fade=t=in:st=0:d={duration}"  # Simplified, bisa di-expand nanti
        else:
            return ""
    
    def _normalize_media_to_segment(
        self, 
        filepath: str, 
        output_path: str, 
        duration: float, 
        width: int, 
        height: int, 
        fps: int = 30,
        ken_burns_config: Optional[dict] = None
    ) -> tuple:
        """
        Normalize media file ke video segment.
        
        Phase 3: Support Ken Burns effect untuk images.
        """
        if FFmpegManager.is_image_file(filepath):
            if ken_burns_config:
                # IMAGE dengan Ken Burns effect
                zoom_direction = ken_burns_config.get('zoom_direction', 'in')
                pan_direction = ken_burns_config.get('pan_direction', 'none')
                
                zoompan_filter = self._build_ken_burns_filter(
                    width=width,
                    height=height,
                    duration=duration,
                    zoom_direction=zoom_direction,
                    pan_direction=pan_direction,
                    fps=fps
                )
                
                command = [
                    "ffmpeg",
                    "-y",
                    "-loop", "1",
                    "-framerate", str(fps),
                    "-i", filepath,
                    "-vf", zoompan_filter,
                    "-t", str(duration),
                    "-c:v", "libx264",
                    "-pix_fmt", "yuv420p",
                    "-r", str(fps),
                    output_path
                ]
            else:
                # IMAGE tanpa Ken Burns (static)
                scale_pad_filter = (
                    f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                    f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
                )
                
                command = [
                    "ffmpeg",
                    "-y",
                    "-loop", "1",
                    "-framerate", str(fps),
                    "-i", filepath,
                    "-vf", scale_pad_filter,
                    "-t", str(duration),
                    "-c:v", "libx264",
                    "-pix_fmt", "yuv420p",
                    "-r", str(fps),
                    output_path
                ]
        
        elif FFmpegManager.is_video_file(filepath):
            # VIDEO
            command = [
                "ffmpeg",
                "-y",
                "-i", filepath,
                "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,fps={fps}",
                "-t", str(duration),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-r", str(fps),
                output_path
            ]
        
        else:
            # Unknown type, fallback ke static image
            scale_pad_filter = (
                f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2"
            )
            
            command = [
                "ffmpeg",
                "-y",
                "-loop", "1",
                "-framerate", str(fps),
                "-i", filepath,
                "-vf", scale_pad_filter,
                "-t", str(duration),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-r", str(fps),
                output_path
            ]
        
        success, stdout, stderr = self.ffmpeg_manager.run_command(command)
        return success, command, stdout, stderr
    
    def _execute_merge_pipeline(self, job: RenderJob, project_data: dict) -> bool:
        """Eksekusi merge/combine pipeline dengan Ken Burns support."""
        input_files = project_data.get('input_files', [])
        output_path = job.output_path
        duration_per_image = project_data.get('duration_per_image', 3.0)
        bgm_path = project_data.get('bgm_path', '')
        aspect_ratio = project_data.get('aspect_ratio', '16:9')
        fps = project_data.get('fps', 30)
        
        # Phase 3: Ken Burns configuration
        ken_burns_enabled = project_data.get('ken_burns_enabled', False)
        ken_burns_config = project_data.get('ken_burns_config', {})
        
        if not input_files:
            error_msg = "No input files provided"
            job.fail(error_msg)
            job.metadata['failed_stage'] = 'validation'
            return False
        
        for filepath in input_files:
            if not os.path.exists(filepath):
                error_msg = f"Input file not found: {filepath}"
                job.fail(error_msg)
                job.metadata['failed_stage'] = 'validation'
                return False
        
        width, height = AspectRatio.get_resolution(aspect_ratio)
        
        with tempfile.TemporaryDirectory() as temp_dir:
            # Step 1: Normalize semua input
            normalized_files = []
            for i, filepath in enumerate(input_files):
                normalized_path = os.path.join(temp_dir, f"normalized_{i}.mp4")
                
                # Phase 3: Apply Ken Burns jika enabled
                kb_config = ken_burns_config if ken_burns_enabled else None
                
                success, command, stdout, stderr = self._normalize_media_to_segment(
                    filepath=filepath,
                    output_path=normalized_path,
                    duration=duration_per_image,
                    width=width,
                    height=height,
                    fps=fps,
                    ken_burns_config=kb_config
                )
                
                if not success:
                    error_msg = f"Failed to normalize {filepath}"
                    job.fail(error_msg)
                    job.metadata['failed_stage'] = 'normalize'
                    job.metadata['failed_file'] = filepath
                    job.metadata['failed_command'] = ' '.join(command)
                    job.metadata['ffmpeg_stderr'] = stderr
                    return False
                
                normalized_files.append(normalized_path)
            
            # Step 2: Concatenate
            concat_file = os.path.join(temp_dir, "concat_list.txt")
            with open(concat_file, 'w') as f:
                for filepath in normalized_files:
                    safe_path = filepath.replace('\\', '/')
                    f.write(f"file '{safe_path}'\n")
            
            concat_output = os.path.join(temp_dir, "concatenated.mp4")
            command = [
                "ffmpeg",
                "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", concat_file,
                "-c", "copy",
                concat_output
            ]
            
            success, stdout, stderr = self.ffmpeg_manager.run_command(command)
            if not success:
                error_msg = "Failed to concatenate files"
                job.fail(error_msg)
                job.metadata['failed_stage'] = 'concatenate'
                job.metadata['failed_command'] = ' '.join(command)
                job.metadata['ffmpeg_stderr'] = stderr
                return False
            
            # Step 3: Add BGM atau copy
            if bgm_path and os.path.exists(bgm_path):
                command = [
                    "ffmpeg",
                    "-y",
                    "-i", concat_output,
                    "-i", bgm_path,
                    "-c:v", "copy",
                    "-c:a", "aac",
                    "-shortest",
                    output_path
                ]
                
                success, stdout, stderr = self.ffmpeg_manager.run_command(command)
                if not success:
                    error_msg = "Failed to add BGM"
                    job.fail(error_msg)
                    job.metadata['failed_stage'] = 'add_bgm'
                    job.metadata['failed_command'] = ' '.join(command)
                    job.metadata['ffmpeg_stderr'] = stderr
                    return False
            else:
                try:
                    shutil.copy(concat_output, output_path)
                except Exception as e:
                    error_msg = f"Failed to copy output file: {str(e)}"
                    job.fail(error_msg)
                    job.metadata['failed_stage'] = 'copy_output'
                    return False
        
        return True
    
    def _validate_render_artifact(self, job: RenderJob, project_data: dict) -> bool:
        """Validasi artifact video memenuhi kontrak render."""
        output_path = job.output_path
        
        input_files = project_data.get('input_files', [])
        duration_per_file = project_data.get('duration_per_image', 3.0)
        expected_total_duration = len(input_files) * duration_per_file
        
        duration_tolerance = expected_total_duration * 0.1
        min_duration = expected_total_duration - duration_tolerance
        max_duration = expected_total_duration + duration_tolerance
        
        aspect_ratio = project_data.get('aspect_ratio', '16:9')
        width, height = AspectRatio.get_resolution(aspect_ratio)
        fps = project_data.get('fps', 30)
        
        min_frames = int(expected_total_duration * fps * 0.9)
        
        is_valid, report = self.ffmpeg_manager.validate_artifact(
            filepath=output_path,
            expected_duration_min=min_duration,
            expected_duration_max=max_duration,
            expected_width=width,
            expected_height=height,
            expected_fps=f"{fps}/1",
            min_frames=min_frames
        )
        
        job.metadata['artifact_validation'] = report
        
        if not is_valid:
            errors = report.get('errors', [])
            error_msg = "Artifact validation failed:\n" + "\n".join(f"  - {e}" for e in errors)
            job.fail(error_msg)
        
        return is_valid
    
    def _execute_image_to_video_pipeline(self, job: RenderJob, project_data: dict) -> bool:
        """Placeholder untuk Phase 3+."""
        error_msg = "Image-to-Video pipeline not implemented yet"
        job.fail(error_msg)
        job.metadata['failed_stage'] = 'not_implemented'
        return False
    
    def _execute_text_to_video_pipeline(self, job: RenderJob, project_data: dict) -> bool:
        """Placeholder untuk Phase 4."""
        error_msg = "Text-to-Video pipeline not implemented yet (Phase 4)"
        job.fail(error_msg)
        job.metadata['failed_stage'] = 'not_implemented'
        return False
    
    def get_job_status(self, job: RenderJob) -> dict:
        """Dapatkan status job."""
        return {
            'id': job.id,
            'status': job.status.value,
            'progress': job.progress,
            'error': job.error_message,
            'metadata': job.metadata
        }
    
    def cancel_job(self, job: RenderJob) -> bool:
        """Batalkan job."""
        job.cancel()
        return True