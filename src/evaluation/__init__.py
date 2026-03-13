"""
Evaluation Suite for Financial Research Agent
Implements RAG evaluation metrics including faithfulness, relevance, and context quality.
"""

from .rag_evaluator import RAGEvaluator, EvaluationResult, EvaluationMetrics
from .metrics import (
    faithfulness_score,
    answer_relevance_score,
    context_precision_score,
    context_recall_score,
    answer_correctness_score
)

__all__ = [
    'RAGEvaluator',
    'EvaluationResult',
    'EvaluationMetrics',
    'faithfulness_score',
    'answer_relevance_score',
    'context_precision_score',
    'context_recall_score',
    'answer_correctness_score'
]
