"""
Aspect Ratio Utility - Kalkulasi dan preset aspect ratio.

Mendukung:
- 16:9 (Landscape - YouTube, Website)
- 9:16 (Portrait - TikTok, Reels, Shorts)
- 1:1 (Square - Instagram Feed)
"""

from typing import Tuple, Dict


class AspectRatio:
    """Utility untuk aspect ratio."""
    
    # Preset aspect ratios
    PRESETS = {
        "16:9": (1920, 1080),  # Landscape
        "9:16": (1080, 1920),  # Portrait
        "1:1": (1080, 1080),   # Square
        "4:3": (1440, 1080),   # Classic TV
        "21:9": (2560, 1080),  # Ultrawide
    }
    
    @classmethod
    def get_resolution(cls, aspect_ratio: str, base_height: int = 1080) -> Tuple[int, int]:
        """
        Dapatkan resolusi berdasarkan aspect ratio.
        
        Args:
            aspect_ratio: Aspect ratio (misal: "16:9", "9:16", "1:1")
            base_height: Base height untuk kalkulasi (default: 1080)
            
        Returns:
            Tuple[int, int]: (width, height)
        """
        if aspect_ratio in cls.PRESETS:
            preset_width, preset_height = cls.PRESETS[aspect_ratio]
            # Scale berdasarkan base_height
            scale = base_height / preset_height
            width = int(preset_width * scale)
            height = int(preset_height * scale)
            return (width, height)
        
        # Parse custom aspect ratio (misal: "16:9")
        try:
            parts = aspect_ratio.split(":")
            if len(parts) == 2:
                w_ratio = float(parts[0])
                h_ratio = float(parts[1])
                width = int(base_height * (w_ratio / h_ratio))
                return (width, base_height)
        except:
            pass
        
        # Default ke 16:9
        return (1920, 1080)
    
    @classmethod
    def get_ffmpeg_scale_filter(cls, aspect_ratio: str, base_height: int = 1080) -> str:
        """
        Dapatkan FFmpeg scale filter untuk aspect ratio tertentu.
        
        Args:
            aspect_ratio: Aspect ratio
            base_height: Base height
            
        Returns:
            str: FFmpeg scale filter (misal: "scale=1920:1080")
        """
        width, height = cls.get_resolution(aspect_ratio, base_height)
        return f"scale={width}:{height}"
    
    @classmethod
    def get_all_presets(cls) -> Dict[str, Tuple[int, int]]:
        """
        Dapatkan semua preset aspect ratio.
        
        Returns:
            Dict[str, Tuple[int, int]]: Dictionary preset
        """
        return cls.PRESETS.copy()