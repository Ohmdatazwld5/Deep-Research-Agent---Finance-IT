"""
RAG Evaluator - Main evaluation engine for the Financial Research Agent.

Provides comprehensive evaluation of RAG system performance using:
- Faithfulness: Answer grounded in retrieved context
- Answer Relevance: Answer addresses the question
- Context Precision: Retrieved documents are relevant
- Context Recall: Context covers ground truth information  
- Answer Correctness: Answer matches expected output

Supports both individual query evaluation and batch evaluation with aggregated metrics.
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import json
import statistics
from pathlib import Path

from .metrics import (
    faithfulness_score,
    answer_relevance_score,
    context_precision_score,
    context_recall_score,
    answer_correctness_score,
    MetricResult,
    harmonic_mean
)


@dataclass
class EvaluationResult:
    """Complete evaluation result for a single query"""
    query: str
    answer: str
    contexts: List[str]
    ground_truth: Optional[str]
    
    # Individual metric scores
    faithfulness: MetricResult
    answer_relevance: MetricResult
    context_precision: MetricResult
    context_recall: Optional[MetricResult]
    answer_correctness: Optional[MetricResult]
    
    # Aggregate scores
    overall_score: float
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "query": self.query,
            "answer": self.answer[:500] + "..." if len(self.answer) > 500 else self.answer,
            "num_contexts": len(self.contexts),
            "has_ground_truth": self.ground_truth is not None,
            "metrics": {
                "faithfulness": {
                    "score": self.faithfulness.score,
                    "reasoning": self.faithfulness.reasoning
                },
                "answer_relevance": {
                    "score": self.answer_relevance.score,
                    "reasoning": self.answer_relevance.reasoning
                },
                "context_precision": {
                    "score": self.context_precision.score,
                    "reasoning": self.context_precision.reasoning
                },
                "context_recall": {
                    "score": self.context_recall.score if self.context_recall else None,
                    "reasoning": self.context_recall.reasoning if self.context_recall else "N/A"
                },
                "answer_correctness": {
                    "score": self.answer_correctness.score if self.answer_correctness else None,
                    "reasoning": self.answer_correctness.reasoning if self.answer_correctness else "N/A"
                }
            },
            "overall_score": self.overall_score,
            "timestamp": self.timestamp
        }


@dataclass
class EvaluationMetrics:
    """Aggregated metrics from batch evaluation"""
    num_samples: int
    
    # Mean scores
    mean_faithfulness: float
    mean_answer_relevance: float
    mean_context_precision: float
    mean_context_recall: Optional[float]
    mean_answer_correctness: Optional[float]
    mean_overall: float
    
    # Standard deviations
    std_faithfulness: float
    std_answer_relevance: float
    std_context_precision: float
    
    # Additional statistics
    min_overall: float
    max_overall: float
    median_overall: float
    
    # Pass rates (score > 0.7)
    faithfulness_pass_rate: float
    relevance_pass_rate: float
    precision_pass_rate: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "num_samples": self.num_samples,
            "mean_scores": {
                "faithfulness": round(self.mean_faithfulness, 3),
                "answer_relevance": round(self.mean_answer_relevance, 3),
                "context_precision": round(self.mean_context_precision, 3),
                "context_recall": round(self.mean_context_recall, 3) if self.mean_context_recall else None,
                "answer_correctness": round(self.mean_answer_correctness, 3) if self.mean_answer_correctness else None,
                "overall": round(self.mean_overall, 3)
            },
            "std_devs": {
                "faithfulness": round(self.std_faithfulness, 3),
                "answer_relevance": round(self.std_answer_relevance, 3),
                "context_precision": round(self.std_context_precision, 3)
            },
            "overall_distribution": {
                "min": round(self.min_overall, 3),
                "max": round(self.max_overall, 3),
                "median": round(self.median_overall, 3)
            },
            "pass_rates": {
                "faithfulness": round(self.faithfulness_pass_rate, 3),
                "relevance": round(self.relevance_pass_rate, 3),
                "precision": round(self.precision_pass_rate, 3)
            }
        }
    
    def summary(self) -> str:
        """Generate human-readable summary"""
        return f"""
╔══════════════════════════════════════════════════════════════╗
║             RAG EVALUATION SUMMARY                           ║
╠══════════════════════════════════════════════════════════════╣
║ Samples Evaluated: {self.num_samples:>5}                                   ║
╠══════════════════════════════════════════════════════════════╣
║ METRIC              │ MEAN    │ STD DEV │ PASS RATE         ║
╠─────────────────────┼─────────┼─────────┼───────────────────╣
║ Faithfulness        │ {self.mean_faithfulness:>6.3f}  │ {self.std_faithfulness:>6.3f}  │ {self.faithfulness_pass_rate:>6.1%}            ║
║ Answer Relevance    │ {self.mean_answer_relevance:>6.3f}  │ {self.std_answer_relevance:>6.3f}  │ {self.relevance_pass_rate:>6.1%}            ║
║ Context Precision   │ {self.mean_context_precision:>6.3f}  │ {self.std_context_precision:>6.3f}  │ {self.precision_pass_rate:>6.1%}            ║
╠══════════════════════════════════════════════════════════════╣
║ OVERALL SCORE       │ {self.mean_overall:>6.3f}  │ min: {self.min_overall:.3f} │ max: {self.max_overall:.3f}     ║
╚══════════════════════════════════════════════════════════════╝
"""


class RAGEvaluator:
    """
    Main evaluation engine for the Financial Research Agent.
    
    Evaluates RAG system performance using multiple metrics:
    - Faithfulness
    - Answer Relevance
    - Context Precision
    - Context Recall (requires ground truth)
    - Answer Correctness (requires ground truth)
    
    Example:
        evaluator = RAGEvaluator()
        result = evaluator.evaluate(
            query="What is TCS revenue?",
            answer="TCS revenue is $25 billion",
            contexts=["TCS reported revenue of $25B in FY23..."],
            ground_truth="TCS FY23 revenue was $25 billion"
        )
        print(result.overall_score)
    """
    
    def __init__(
        self,
        llm_evaluator: Optional[Any] = None,
        weights: Optional[Dict[str, float]] = None,
        pass_threshold: float = 0.7
    ):
        """
        Initialize RAG Evaluator.
        
        Args:
            llm_evaluator: Optional LLM client for advanced evaluation
            weights: Custom weights for each metric (should sum to ~1.0)
            pass_threshold: Threshold for pass/fail determination
        """
        self.llm_evaluator = llm_evaluator
        self.pass_threshold = pass_threshold
        
        # Default weights for overall score calculation
        self.weights = weights or {
            "faithfulness": 0.30,
            "answer_relevance": 0.25,
            "context_precision": 0.20,
            "context_recall": 0.15,
            "answer_correctness": 0.10
        }
        
        self.evaluation_history: List[EvaluationResult] = []
    
    def evaluate(
        self,
        query: str,
        answer: str,
        contexts: List[str],
        ground_truth: Optional[str] = None
    ) -> EvaluationResult:
        """
        Evaluate a single RAG response.
        
        Args:
            query: User query
            answer: Generated answer
            contexts: Retrieved context documents
            ground_truth: Optional ground truth answer
        
        Returns:
            EvaluationResult with all metrics
        """
        # Calculate individual metrics
        faith = faithfulness_score(answer, contexts, self.llm_evaluator)
        relevance = answer_relevance_score(query, answer, self.llm_evaluator)
        precision = context_precision_score(query, contexts, ground_truth)
        
        # Optional metrics requiring ground truth
        recall = None
        correctness = None
        
        if ground_truth:
            recall = context_recall_score(contexts, ground_truth, self.llm_evaluator)
            correctness = answer_correctness_score(answer, ground_truth, self.llm_evaluator)
        
        # Calculate overall score
        overall = self._calculate_overall_score(
            faith.score,
            relevance.score,
            precision.score,
            recall.score if recall else None,
            correctness.score if correctness else None
        )
        
        result = EvaluationResult(
            query=query,
            answer=answer,
            contexts=contexts,
            ground_truth=ground_truth,
            faithfulness=faith,
            answer_relevance=relevance,
            context_precision=precision,
            context_recall=recall,
            answer_correctness=correctness,
            overall_score=overall
        )
        
        self.evaluation_history.append(result)
        return result
    
    def _calculate_overall_score(
        self,
        faithfulness: float,
        answer_relevance: float,
        context_precision: float,
        context_recall: Optional[float],
        answer_correctness: Optional[float]
    ) -> float:
        """Calculate weighted overall score"""
        weighted_sum = 0.0
        total_weight = 0.0
        
        # Always included metrics
        weighted_sum += self.weights["faithfulness"] * faithfulness
        total_weight += self.weights["faithfulness"]
        
        weighted_sum += self.weights["answer_relevance"] * answer_relevance
        total_weight += self.weights["answer_relevance"]
        
        weighted_sum += self.weights["context_precision"] * context_precision
        total_weight += self.weights["context_precision"]
        
        # Optional metrics
        if context_recall is not None:
            weighted_sum += self.weights["context_recall"] * context_recall
            total_weight += self.weights["context_recall"]
        
        if answer_correctness is not None:
            weighted_sum += self.weights["answer_correctness"] * answer_correctness
            total_weight += self.weights["answer_correctness"]
        
        return round(weighted_sum / total_weight if total_weight > 0 else 0.0, 3)
    
    def evaluate_batch(
        self,
        samples: List[Dict[str, Any]]
    ) -> Tuple[List[EvaluationResult], EvaluationMetrics]:
        """
        Evaluate a batch of samples.
        
        Args:
            samples: List of dicts with keys: query, answer, contexts, ground_truth (optional)
        
        Returns:
            (list of results, aggregated metrics)
        """
        results = []
        
        for sample in samples:
            result = self.evaluate(
                query=sample["query"],
                answer=sample["answer"],
                contexts=sample["contexts"],
                ground_truth=sample.get("ground_truth")
            )
            results.append(result)
        
        metrics = self._aggregate_metrics(results)
        return results, metrics
    
    def _aggregate_metrics(self, results: List[EvaluationResult]) -> EvaluationMetrics:
        """Aggregate metrics from multiple evaluation results"""
        if not results:
            raise ValueError("No results to aggregate")
        
        # Extract scores
        faithfulness_scores = [r.faithfulness.score for r in results]
        relevance_scores = [r.answer_relevance.score for r in results]
        precision_scores = [r.context_precision.score for r in results]
        overall_scores = [r.overall_score for r in results]
        
        # Optional scores
        recall_scores = [r.context_recall.score for r in results if r.context_recall]
        correctness_scores = [r.answer_correctness.score for r in results if r.answer_correctness]
        
        # Calculate statistics
        def safe_stdev(scores):
            return statistics.stdev(scores) if len(scores) > 1 else 0.0
        
        def pass_rate(scores, threshold):
            return sum(1 for s in scores if s >= threshold) / len(scores) if scores else 0.0
        
        return EvaluationMetrics(
            num_samples=len(results),
            mean_faithfulness=statistics.mean(faithfulness_scores),
            mean_answer_relevance=statistics.mean(relevance_scores),
            mean_context_precision=statistics.mean(precision_scores),
            mean_context_recall=statistics.mean(recall_scores) if recall_scores else None,
            mean_answer_correctness=statistics.mean(correctness_scores) if correctness_scores else None,
            mean_overall=statistics.mean(overall_scores),
            std_faithfulness=safe_stdev(faithfulness_scores),
            std_answer_relevance=safe_stdev(relevance_scores),
            std_context_precision=safe_stdev(precision_scores),
            min_overall=min(overall_scores),
            max_overall=max(overall_scores),
            median_overall=statistics.median(overall_scores),
            faithfulness_pass_rate=pass_rate(faithfulness_scores, self.pass_threshold),
            relevance_pass_rate=pass_rate(relevance_scores, self.pass_threshold),
            precision_pass_rate=pass_rate(precision_scores, self.pass_threshold)
        )
    
    def export_results(self, filepath: str) -> None:
        """Export evaluation history to JSON file"""
        output = {
            "evaluation_date": datetime.now().isoformat(),
            "num_evaluations": len(self.evaluation_history),
            "results": [r.to_dict() for r in self.evaluation_history]
        }
        
        # Add aggregated metrics if we have results
        if self.evaluation_history:
            metrics = self._aggregate_metrics(self.evaluation_history)
            output["aggregated_metrics"] = metrics.to_dict()
        
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w') as f:
            json.dump(output, f, indent=2)
    
    def print_result(self, result: EvaluationResult) -> None:
        """Print formatted evaluation result"""
        print("\n" + "="*60)
        print("RAG EVALUATION RESULT")
        print("="*60)
        print(f"Query: {result.query[:80]}...")
        print(f"Answer Length: {len(result.answer)} chars")
        print(f"Contexts: {len(result.contexts)} documents")
        print("-"*60)
        print(f"Faithfulness:      {result.faithfulness.score:.3f} - {result.faithfulness.reasoning}")
        print(f"Answer Relevance:  {result.answer_relevance.score:.3f} - {result.answer_relevance.reasoning}")
        print(f"Context Precision: {result.context_precision.score:.3f} - {result.context_precision.reasoning}")
        if result.context_recall:
            print(f"Context Recall:    {result.context_recall.score:.3f} - {result.context_recall.reasoning}")
        if result.answer_correctness:
            print(f"Answer Correct:    {result.answer_correctness.score:.3f} - {result.answer_correctness.reasoning}")
        print("-"*60)
        print(f"OVERALL SCORE:     {result.overall_score:.3f}")
        print("="*60 + "\n")
