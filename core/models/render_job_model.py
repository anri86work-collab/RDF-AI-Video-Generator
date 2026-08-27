"""
Render Job Model - Tracking proses render video.

Render Job merepresentasikan satu tugas render yang sedang atau akan dieksekusi.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, Any, Optional
from enum import Enum
import uuid


class JobStatus(Enum):
    """Status render job."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class RenderJob:
    """
    Render Job - Representasi tugas render.
    
    Job dibuat oleh Engine Manager dan dieksekusi oleh Provider.
    """
    
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    project_id: str = ""
    provider_name: str = ""
    status: JobStatus = JobStatus.PENDING
    progress: float = 0.0  # 0.0 - 100.0
    output_path: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    error_message: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def start(self) -> None:
        """Tandai job sebagai dimulai."""
        self.status = JobStatus.RUNNING
        self.started_at = datetime.now().isoformat()
    
    def complete(self) -> None:
        """Tandai job sebagai selesai."""
        self.status = JobStatus.COMPLETED
        self.progress = 100.0
        self.completed_at = datetime.now().isoformat()
    
    def fail(self, error_message: str) -> None:
        """Tandai job sebagai gagal."""
        self.status = JobStatus.FAILED
        self.error_message = error_message
        self.completed_at = datetime.now().isoformat()
    
    def cancel(self) -> None:
        """Batalkan job."""
        self.status = JobStatus.CANCELLED
        self.completed_at = datetime.now().isoformat()
    
    def update_progress(self, progress: float) -> None:
        """Update progress job."""
        self.progress = max(0.0, min(100.0, progress))
    
    def to_dict(self) -> Dict[str, Any]:
        """Konversi ke dictionary."""
        return {
            'id': self.id,
            'project_id': self.project_id,
            'provider_name': self.provider_name,
            'status': self.status.value,
            'progress': self.progress,
            'output_path': self.output_path,
            'created_at': self.created_at,
            'started_at': self.started_at,
            'completed_at': self.completed_at,
            'error_message': self.error_message,
            'metadata': self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RenderJob':
        """Buat dari dictionary."""
        data_copy = data.copy()
        data_copy['status'] = JobStatus(data_copy['status'])
        return cls(**data_copy)