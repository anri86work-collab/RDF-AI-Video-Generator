"""
Engine Interface - Abstract base class untuk semua video engine provider.

Ini adalah kontrak yang harus dipenuhi oleh semua provider (FFmpeg, AI, dll).
Prinsip: UI tidak boleh tahu detail implementasi provider.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
from core.models.project_model import Project
from core.models.render_job_model import RenderJob


class EngineInterface(ABC):
    """
    Abstract base class untuk semua video engine.
    
    Setiap provider (FFmpeg, Local AI, External API) harus mengimplementasi
    interface ini agar bisa digunakan oleh Engine Manager.
    """
    
    @abstractmethod
    def get_provider_name(self) -> str:
        """
        Returns:
            str: Nama provider (misal: "FFmpeg", "StableVideoDiffusion")
        """
        pass
    
    @abstractmethod
    def get_supported_pipelines(self) -> List[str]:
        """
        Returns:
            List[str]: Daftar pipeline yang didukung (misal: ["text_to_video", "image_to_video"])
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Cek apakah provider ini tersedia dan siap digunakan.
        
        Returns:
            bool: True jika provider siap, False jika tidak
        """
        pass
    
    @abstractmethod
    def validate_project(self, project: Project) -> bool:
        """
        Validasi apakah project bisa diproses oleh provider ini.
        
        Args:
            project: Project yang akan divalidasi
            
        Returns:
            bool: True jika valid, False jika tidak
        """
        pass
    
    @abstractmethod
    def create_render_job(self, project: Project) -> RenderJob:
        """
        Buat render job dari project.
        
        Args:
            project: Project yang akan di-render
            
        Returns:
            RenderJob: Job yang sudah dibuat
        """
        pass
    
    @abstractmethod
    def execute_render_job(self, job: RenderJob) -> bool:
        """
        Eksekusi render job.
        
        Args:
            job: Job yang akan dieksekusi
            
        Returns:
            bool: True jika berhasil, False jika gagal
        """
        pass
    
    @abstractmethod
    def get_job_status(self, job: RenderJob) -> dict:
        """
        Dapatkan status render job.
        
        Args:
            job: Job yang akan dicek
            
        Returns:
            dict: Status job (progress, status, error, dll)
        """
        pass
    
    @abstractmethod
    def cancel_job(self, job: RenderJob) -> bool:
        """
        Batalkan render job yang sedang berjalan.
        
        Args:
            job: Job yang akan dibatalkan
            
        Returns:
            bool: True jika berhasil dibatalkan, False jika tidak
        """
        pass