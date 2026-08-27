"""
Engine Manager - Orchestrate semua engine provider.

Engine Manager bertanggung jawab untuk:
- Mendaftarkan provider yang tersedia
- Memilih provider yang sesuai untuk pipeline tertentu
- Mengkoordinasi eksekusi render job
"""

from typing import Dict, List, Optional
from core.contracts.engine_interface import EngineInterface
from core.models.project_model import Project
from core.models.render_job_model import RenderJob
from core.models.provider_model import ProviderInfo, ProviderType
from core.engines.providers.ffmpeg_provider import FFmpegProvider


class EngineManager:
    """Manager untuk semua video engine."""
    
    def __init__(self):
        """Inisialisasi Engine Manager."""
        self.providers: Dict[str, EngineInterface] = {}
        self._register_default_providers()
    
    def _register_default_providers(self):
        """Daftarkan provider default."""
        # FFmpeg Provider (v1.0)
        ffmpeg_provider = FFmpegProvider()
        self.register_provider(ffmpeg_provider)
        
        # TODO: Di masa depan, daftarkan AI provider di sini
        # ai_provider = LocalAIProvider()
        # self.register_provider(ai_provider)
    
    def register_provider(self, provider: EngineInterface) -> None:
        """
        Daftarkan provider.
        
        Args:
            provider: Provider yang akan didaftarkan
        """
        self.providers[provider.get_provider_name()] = provider
    
    def get_provider(self, name: str) -> Optional[EngineInterface]:
        """
        Dapatkan provider berdasarkan nama.
        
        Args:
            name: Nama provider
            
        Returns:
            EngineInterface: Provider, atau None jika tidak ditemukan
        """
        return self.providers.get(name)
    
    def get_available_providers(self) -> List[ProviderInfo]:
        """
        Dapatkan daftar provider yang tersedia.
        
        Returns:
            List[ProviderInfo]: Daftar provider
        """
        providers_info = []
        for name, provider in self.providers.items():
            info = ProviderInfo(
                name=provider.get_provider_name(),
                type=ProviderType.FFMPEG if name == "FFmpeg" else ProviderType.LOCAL_AI,
                version="1.0",
                description=f"{name} video engine",
                supported_pipelines=provider.get_supported_pipelines(),
                is_available=provider.is_available()
            )
            providers_info.append(info)
        return providers_info
    
    def select_provider_for_pipeline(self, pipeline_type: str) -> Optional[EngineInterface]:
        """
        Pilih provider yang sesuai untuk pipeline tertentu.
        
        Args:
            pipeline_type: Jenis pipeline (misal: "text_to_video")
            
        Returns:
            EngineInterface: Provider yang sesuai, atau None jika tidak ada
        """
        for provider in self.providers.values():
            if provider.is_available() and pipeline_type in provider.get_supported_pipelines():
                return provider
        return None
    
    def create_render_job(self, project: Project, provider_name: Optional[str] = None) -> Optional[RenderJob]:
        """
        Buat render job.
        
        Args:
            project: Project yang akan di-render
            provider_name: Nama provider (optional, akan dipilih otomatis jika tidak diset)
            
        Returns:
            RenderJob: Job yang dibuat, atau None jika gagal
        """
        # Pilih provider
        if provider_name:
            provider = self.get_provider(provider_name)
        else:
            # Auto-select berdasarkan pipeline type
            # Untuk saat ini, gunakan FFmpeg
            provider = self.get_provider("FFmpeg")
        
        if not provider or not provider.is_available():
            return None
        
        # Validasi project
        if not provider.validate_project(project):
            return None
        
        # Buat job
        return provider.create_render_job(project)
    
    def execute_render_job(self, job: RenderJob) -> bool:
        """
        Eksekusi render job.
        
        Args:
            job: Job yang akan dieksekusi
            
        Returns:
            bool: True jika berhasil, False jika gagal
        """
        provider = self.get_provider(job.provider_name)
        if not provider:
            return False
        
        return provider.execute_render_job(job)
    
    def get_job_status(self, job: RenderJob) -> dict:
        """
        Dapatkan status job.
        
        Args:
            job: Job yang akan dicek
            
        Returns:
            dict: Status job
        """
        provider = self.get_provider(job.provider_name)
        if not provider:
            return {'error': 'Provider not found'}
        
        return provider.get_job_status(job)
    
    def cancel_job(self, job: RenderJob) -> bool:
        """
        Batalkan job.
        
        Args:
            job: Job yang akan dibatalkan
            
        Returns:
            bool: True jika berhasil, False jika gagal
        """
        provider = self.get_provider(job.provider_name)
        if not provider:
            return False
        
        return provider.cancel_job(job)