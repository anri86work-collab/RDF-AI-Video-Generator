"""
FFmpeg Manager - Wrapper untuk FFmpeg binary.

CA-003: Added artifact validation capability.
"""

import os
import subprocess
import re
import json
from typing import Optional, Tuple, List, Dict


class FFmpegManager:
    """Manager untuk FFmpeg binary."""
    
    def __init__(self):
        """Inisialisasi FFmpeg Manager."""
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.ffmpeg_path = os.path.join(base_dir, "ffmpeg", "ffmpeg.exe")
        self.ffprobe_path = os.path.join(base_dir, "ffmpeg", "ffprobe.exe")
    
    def is_ready(self) -> bool:
        """Cek apakah FFmpeg tersedia."""
        return os.path.exists(self.ffmpeg_path) and os.path.exists(self.ffprobe_path)
    
    def get_ffmpeg_path(self) -> Optional[str]:
        """Dapatkan path FFmpeg."""
        return self.ffmpeg_path if self.is_ready() else None
    
    def get_ffprobe_path(self) -> Optional[str]:
        """Dapatkan path FFprobe."""
        return self.ffprobe_path if self.is_ready() else None
    
    def run_command(self, command: list, timeout: Optional[int] = None) -> Tuple[bool, str, str]:
        """Jalankan perintah FFmpeg."""
        if not self.is_ready():
            return False, "", "FFmpeg not found"
        
        try:
            if command[0] == "ffmpeg":
                command[0] = self.ffmpeg_path
            elif command[0] == "ffprobe":
                command[0] = self.ffprobe_path
            
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            
            return result.returncode == 0, result.stdout, result.stderr
            
        except subprocess.TimeoutExpired:
            return False, "", "Command timed out"
        except Exception as e:
            return False, "", str(e)
    
    def get_version(self) -> Optional[str]:
        """Dapatkan versi FFmpeg."""
        success, stdout, stderr = self.run_command(["ffmpeg", "-version"])
        if success:
            lines = stdout.split('\n')
            if lines:
                return lines[0]
        return None
    
    def get_media_info(self, filepath: str) -> Optional[dict]:
        """Dapatkan informasi media menggunakan FFprobe."""
        if not os.path.exists(filepath):
            return None
        
        command = [
            "ffprobe",
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            filepath
        ]
        
        success, stdout, stderr = self.run_command(command)
        
        if success:
            try:
                return json.loads(stdout)
            except:
                return None
        return None
    
    def get_duration(self, filepath: str) -> Optional[float]:
        """Dapatkan durasi media dalam detik."""
        info = self.get_media_info(filepath)
        if info and 'format' in info and 'duration' in info['format']:
            try:
                return float(info['format']['duration'])
            except:
                return None
        return None
    
    def get_frame_count(self, filepath: str) -> Optional[int]:
        """
        CA-003: Dapatkan jumlah frame dalam video.
        
        Returns:
            int: Jumlah frame, atau None jika gagal
        """
        info = self.get_media_info(filepath)
        if not info or 'streams' not in info:
            return None
        
        # Cari video stream
        for stream in info['streams']:
            if stream.get('codec_type') == 'video':
                # Coba nb_frames dulu
                if 'nb_frames' in stream:
                    try:
                        return int(stream['nb_frames'])
                    except:
                        pass
                
                # Fallback: hitung dari duration * fps
                duration = self.get_duration(filepath)
                fps_str = stream.get('r_frame_rate', '30/1')
                try:
                    num, den = fps_str.split('/')
                    fps = float(num) / float(den)
                    if duration and fps > 0:
                        return int(duration * fps)
                except:
                    pass
        
        return None
    
    def get_video_stream_info(self, filepath: str) -> Optional[dict]:
        """
        CA-003: Dapatkan info video stream (codec, width, height, fps).
        
        Returns:
            dict: Video stream info, atau None jika tidak ada video stream
        """
        info = self.get_media_info(filepath)
        if not info or 'streams' not in info:
            return None
        
        for stream in info['streams']:
            if stream.get('codec_type') == 'video':
                return {
                    'codec': stream.get('codec_name'),
                    'width': stream.get('width'),
                    'height': stream.get('height'),
                    'fps': stream.get('r_frame_rate'),
                    'nb_frames': stream.get('nb_frames')
                }
        
        return None
    
    def validate_artifact(
        self, 
        filepath: str,
        expected_duration_min: Optional[float] = None,
        expected_duration_max: Optional[float] = None,
        expected_width: Optional[int] = None,
        expected_height: Optional[int] = None,
        expected_fps: Optional[str] = None,
        min_frames: Optional[int] = None
    ) -> Tuple[bool, dict]:
        """
        CA-003: Validasi artifact video memenuhi kontrak render.
        
        Args:
            filepath: Path file video
            expected_duration_min: Durasi minimum (detik)
            expected_duration_max: Durasi maksimum (detik)
            expected_width: Lebar yang diharapkan
            expected_height: Tinggi yang diharapkan
            expected_fps: FPS yang diharapkan (format "30/1")
            min_frames: Jumlah frame minimum
            
        Returns:
            Tuple[bool, dict]: (is_valid, validation_report)
        """
        report = {
            'exists': False,
            'has_video_stream': False,
            'codec': None,
            'width': None,
            'height': None,
            'fps': None,
            'duration': None,
            'frame_count': None,
            'file_size_mb': None,
            'errors': []
        }
        
        # Check file exists
        if not os.path.exists(filepath):
            report['errors'].append(f"File not found: {filepath}")
            return False, report
        
        report['exists'] = True
        report['file_size_mb'] = os.path.getsize(filepath) / (1024 * 1024)
        
        # Get media info
        info = self.get_media_info(filepath)
        if not info:
            report['errors'].append("Failed to probe media info")
            return False, report
        
        # Get video stream
        video_stream = self.get_video_stream_info(filepath)
        if not video_stream:
            report['errors'].append("No video stream found")
            return False, report
        
        report['has_video_stream'] = True
        report['codec'] = video_stream.get('codec')
        report['width'] = video_stream.get('width')
        report['height'] = video_stream.get('height')
        report['fps'] = video_stream.get('fps')
        report['duration'] = self.get_duration(filepath)
        report['frame_count'] = self.get_frame_count(filepath)
        
        # Validate against expectations
        is_valid = True
        
        if expected_duration_min is not None and report['duration'] is not None:
            if report['duration'] < expected_duration_min:
                report['errors'].append(
                    f"Duration too short: {report['duration']:.3f}s < {expected_duration_min}s"
                )
                is_valid = False
        
        if expected_duration_max is not None and report['duration'] is not None:
            if report['duration'] > expected_duration_max:
                report['errors'].append(
                    f"Duration too long: {report['duration']:.3f}s > {expected_duration_max}s"
                )
                is_valid = False
        
        if expected_width is not None and report['width'] != expected_width:
            report['errors'].append(
                f"Width mismatch: {report['width']} != {expected_width}"
            )
            is_valid = False
        
        if expected_height is not None and report['height'] != expected_height:
            report['errors'].append(
                f"Height mismatch: {report['height']} != {expected_height}"
            )
            is_valid = False
        
        if expected_fps is not None and report['fps'] != expected_fps:
            report['errors'].append(
                f"FPS mismatch: {report['fps']} != {expected_fps}"
            )
            is_valid = False
        
        if min_frames is not None and report['frame_count'] is not None:
            if report['frame_count'] < min_frames:
                report['errors'].append(
                    f"Frame count too low: {report['frame_count']} < {min_frames}"
                )
                is_valid = False
        
        return is_valid, report
    
    def parse_progress(self, stderr: str, total_duration: float) -> float:
        """Parse progress dari FFmpeg stderr output."""
        time_pattern = r'time=(\d{2}):(\d{2}):(\d{2})\.(\d{2})'
        matches = re.findall(time_pattern, stderr)
        
        if matches:
            last_match = matches[-1]
            hours = int(last_match[0])
            minutes = int(last_match[1])
            seconds = int(last_match[2])
            centiseconds = int(last_match[3])
            
            current_time = hours * 3600 + minutes * 60 + seconds + centiseconds / 100.0
            
            if total_duration > 0:
                progress = (current_time / total_duration) * 100.0
                return min(100.0, max(0.0, progress))
        
        return 0.0
    
    @staticmethod
    def is_image_file(filepath: str) -> bool:
        """
        CA-003: Deteksi apakah file adalah image berdasarkan ekstensi.
        
        Returns:
            bool: True jika file adalah image
        """
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'}
        ext = os.path.splitext(filepath)[1].lower()
        return ext in image_extensions
    
    @staticmethod
    def is_video_file(filepath: str) -> bool:
        """
        CA-003: Deteksi apakah file adalah video berdasarkan ekstensi.
        
        Returns:
            bool: True jika file adalah video
        """
        video_extensions = {'.mp4', '.mov', '.avi', '.mkv', '.wmv', '.flv', '.webm', '.m4v'}
        ext = os.path.splitext(filepath)[1].lower()
        return ext in video_extensions