"""
RenderPlan — Provider-agnostic render plan.

CORRECTION #7: RenderPlan parameters MUST NEVER contain
provider-specific command strings. Hanya WHAT, bukan HOW.

CORRECTION #5: Semua duration di RenderPlan adalah CONCRETE
(tidak ada None, tidak ada float('inf')).
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Any, List


class RenderOperation(Enum):
    """Operasi render yang provider-agnostic."""
    NORMALIZE_CLIP = "normalize_clip"
    APPLY_TRANSITION = "apply_transition"
    CONCATENATE_CLIPS = "concatenate_clips"
    MIX_AUDIO = "mix_audio"
    APPLY_OVERLAY = "apply_overlay"
    FINAL_COMPOSITE = "final_composite"


@dataclass
class RenderStep:
    """
    Satu langkah dalam render plan.
    
    CORRECTION #7:
    parameters hanya boleh berisi provider-agnostic data.
    TIDAK boleh berisi FFmpeg command strings.
    """
    id: str
    operation: RenderOperation
    parameters: Dict[str, Any]
    dependencies: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'operation': self.operation.value,
            'parameters': self.parameters,
            'dependencies': self.dependencies
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RenderStep':
        return cls(
            id=data['id'],
            operation=RenderOperation(data['operation']),
            parameters=data['parameters'],
            dependencies=data.get('dependencies', [])
        )


@dataclass
class RenderPlan:
    """
    Provider-agnostic render plan.
    
    CORRECTION #5:
    Semua duration di RenderPlan adalah CONCRETE (float).
    Tidak ada None, tidak ada float('inf').
    
    CORRECTION #7:
    Tidak ada provider-specific command strings di parameters.
    """
    composition_id: str
    steps: List[RenderStep]
    total_duration: float  # CONCRETE, bukan None
    output_config: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'composition_id': self.composition_id,
            'steps': [s.to_dict() for s in self.steps],
            'total_duration': self.total_duration,
            'output_config': self.output_config
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RenderPlan':
        steps = [RenderStep.from_dict(s) for s in data.get('steps', [])]
        return cls(
            composition_id=data['composition_id'],
            steps=steps,
            total_duration=data['total_duration'],
            output_config=data['output_config']
        )