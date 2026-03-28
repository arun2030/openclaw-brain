"""Reasoning Engine - Multi-type reasoning for Vertex Engine"""

from .deductive import DeductiveReasoning
from .inductive import InductiveReasoning
from .abductive import AbductiveReasoning

__all__ = ['DeductiveReasoning', 'InductiveReasoning', 'AbductiveReasoning']
