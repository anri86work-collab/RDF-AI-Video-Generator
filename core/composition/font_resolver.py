"""
Font Resource Resolver — Deterministic font resolution.

CORRECTION #1: Font name ≠ font resource exists.
Font must be resolved to concrete resource path before rendering.
"""

import os
from dataclasses import dataclass
from typing import Optional


class FontNotFoundError(Exception):
    """Raised when font resource cannot be resolved."""
    pass


@dataclass
class ResolvedFont:
    """Concrete font resource with validated path."""
    name: str
    path: str  # Guaranteed to exist
    
    def to_dict(self) -> dict:
        return {'name': self.name, 'path': self.path}


class FontResolver:
    """
    Resolve font names to concrete resource paths.
    
    Font search policy (per Architect directive):
    - Primary: resources/fonts/ directory (controlled)
    - NOT OS-wide font discovery (non-deterministic)
    - Missing font = explicit error, not silent substitution
    """
    
    def __init__(self, fonts_dir: Optional[str] = None):
        """
        Initialize FontResolver.
        
        Args:
            fonts_dir: Path to fonts directory. If None, use default.
        """
        if fonts_dir is None:
            # Default: resources/fonts/ relative to project root
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            self.fonts_dir = os.path.join(base_dir, "resources", "fonts")
        else:
            self.fonts_dir = fonts_dir
    
    def resolve(self, font_name: str) -> ResolvedFont:
        """
        Resolve font name to concrete resource.
        
        Args:
            font_name: Font name (e.g., "Arial")
            
        Returns:
            ResolvedFont with validated path
            
        Raises:
            FontNotFoundError: If font cannot be resolved
        """
        if not font_name:
            raise FontNotFoundError("Font name is empty")
        
        # Check if fonts directory exists
        if not os.path.isdir(self.fonts_dir):
            raise FontNotFoundError(
                f"Fonts directory does not exist: {self.fonts_dir}"
            )
        
        # Try to find font file
        # Supported extensions: .ttf, .otf, .woff, .woff2
        extensions = ['.ttf', '.otf', '.woff', '.woff2']
        
        for ext in extensions:
            font_path = os.path.join(self.fonts_dir, f"{font_name}{ext}")
            if os.path.isfile(font_path):
                return ResolvedFont(name=font_name, path=font_path)
        
        # Font not found
        raise FontNotFoundError(
            f"Font '{font_name}' not found in {self.fonts_dir}. "
            f"Searched extensions: {', '.join(extensions)}"
        )
    
    def is_available(self, font_name: str) -> bool:
        """Check if font is available without raising exception."""
        try:
            self.resolve(font_name)
            return True
        except FontNotFoundError:
            return False