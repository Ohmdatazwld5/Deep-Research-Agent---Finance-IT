"""
Run RAG Evaluation Suite
Evaluates the Financial Research Agent with sample queries.

Usage:
    python run_evaluation.py
    python run_evaluation.py --output results.json
    python run_evaluation.py --mock  # Run with mock data (no dependencies needed)
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

from src.evaluation import RAGEvaluator, EvaluationMetrics


# Sample evaluation dataset
EVALUATION_SAMPLES = [
    {
        "query": "What is TCS revenue in FY2023?",
        "ground_truth": "TCS reported revenue of approximately $25 billion in FY2023.",
        "expected_entities": ["TCS", "revenue", "FY2023"]
    },
    {
        "query": "Compare Infosys and Wipro profit margins",
        "ground_truth": "Infosys has a profit margin of approximately 21%, while Wipro has around 16-17%.",
        "expected_entities": ["Infosys", "Wipro", "profit margin"]
    },
    {
        "query": "What are the growth trends in Indian IT sector?",
        "ground_truth": "Indian IT sector showing 8-10% growth driven by cloud and AI adoption.",
        "expected_entities": ["IT sector", "growth", "India"]
    },
    {
        "query": "List major pharmaceutical companies in India",
        "ground_truth": "Major Indian pharma companies include Sun Pharma, Dr. Reddy's, Cipla, Lupin, and Aurobindo.",
        "expected_entities": ["Sun Pharma", "Dr. Reddy's", "Cipla"]
    },
    {
        "query": "What is the market cap of Reliance Industries?",
        "ground_truth": "Reliance Industries has a market capitalization of approximately $200 billion.",
        "expected_entities": ["Reliance Industries", "market cap"]
    }
]


def run_evaluation(rag_service, samples: list, output_path: str = None) -> EvaluationMetrics:
    """
    Run evaluation on the RAG service.
    
    Args:
        rag_service: The RAG service to evaluate
        samples: List of evaluation samples
        output_path: Optional path to save results
    
    Returns:
        Aggregated evaluation metrics
    """
    evaluator = RAGEvaluator()
    
    print("\n" + "="*60)
    print("FINANCIAL RESEARCH AGENT - RAG EVALUATION")
    print("="*60)
    print(f"Evaluating {len(samples)} samples...")
    print("-"*60)
    
    results = []
    
    for i, sample in enumerate(samples, 1):
        print(f"\n[{i}/{len(samples)}] Query: {sample['query'][:50]}...")
        
        try:
            # Get RAG response
            rag_result = rag_service.query(sample["query"])
            
            answer = rag_result.get("answer", "")
            contexts = rag_result.get("contexts", [])
            
            # Evaluate
            result = evaluator.evaluate(
                query=sample["query"],
                answer=answer,
                contexts=contexts,
                ground_truth=sample.get("ground_truth")
            )
            
            results.append(result)
            
            # Print quick summary
            print(f"   Faithfulness: {result.faithfulness.score:.2f}")
            print(f"   Relevance:    {result.answer_relevance.score:.2f}")
            print(f"   Precision:    {result.context_precision.score:.2f}")
            print(f"   Overall:      {result.overall_score:.2f}")
            
        except Exception as e:
            print(f"   ERROR: {str(e)}")
            continue
    
    # Calculate aggregated metrics
    if results:
        metrics = evaluator._aggregate_metrics(results)
        
        # Print summary
        print(metrics.summary())
        
        # Export results if path provided
        if output_path:
            evaluator.export_results(output_path)
            print(f"\nResults saved to: {output_path}")
        
        return metrics
    else:
        print("\nNo successful evaluations to aggregate.")
        return None


def run_mock_evaluation() -> EvaluationMetrics:
    """
    Run evaluation with mock data (for testing without RAG service).
    """
    evaluator = RAGEvaluator()
    
    print("\n" + "="*60)
    print("RAG EVALUATION - MOCK MODE")
    print("="*60)
    
    # Mock evaluation samples
    mock_samples = [
        {
            "query": "What is TCS revenue?",
            "answer": "TCS reported revenue of $25 billion in FY2023, with 8% year-over-year growth. The company maintained its position as India's largest IT services firm.",
            "contexts": [
                "TCS FY2023 Results: Total revenue reached $25 billion, up 8% from previous year.",
                "TCS remains the market leader in Indian IT services sector.",
                "The company employs over 600,000 professionals globally."
            ],
            "ground_truth": "TCS revenue in FY2023 was $25 billion with 8% growth."
        },
        {
            "query": "Compare Infosys and Wipro",
            "answer": "Infosys has higher revenue at $18B compared to Wipro's $12B. Infosys also has better profit margins at 21% vs Wipro's 16%.",
            "contexts": [
                "Infosys FY2023: Revenue $18 billion, operating margin 21%.",
                "Wipro FY2023: Revenue $12 billion, operating margin 16%.",
                "Both compete in IT services market."
            ],
            "ground_truth": "Infosys has $18B revenue, 21% margin. Wipro has $12B revenue, 16% margin."
        },
        {
            "query": "What is the IT sector outlook?",
            "answer": "The Indian IT sector is expected to grow 8-10% driven by digital transformation, cloud adoption, and AI services.",
            "contexts": [
                "IT sector growth projections: 8-10% for 2024-2025.",
                "Key drivers: cloud migration, digital transformation, AI services.",
                "Major players: TCS, Infosys, Wipro, HCL."
            ],
            "ground_truth": "Indian IT sector outlook is positive with 8-10% growth expected."
        }
    ]
    
    results, metrics = evaluator.evaluate_batch(mock_samples)
    
    # Print individual results
    for i, result in enumerate(results, 1):
        print(f"\n[Sample {i}] {result.query[:40]}...")
        print(f"   Overall Score: {result.overall_score:.3f}")
    
    # Print aggregate summary
    print(metrics.summary())
    
    return metrics


def main():
    parser = argparse.ArgumentParser(description="Run RAG Evaluation Suite")
    parser.add_argument("--output", "-o", type=str, help="Output file path for results JSON")
    parser.add_argument("--mock", action="store_true", help="Run with mock data (no RAG service needed)")
    args = parser.parse_args()
    
    if args.mock:
        metrics = run_mock_evaluation()
    else:
        try:
            # Import RAG service only when needed
            from src.services import get_qwen_rag_service
            
            # Initialize RAG service
            print("Initializing RAG service...")
            rag_service = get_qwen_rag_service()
            
            # Run evaluation
            output_path = args.output or f"evaluation_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            metrics = run_evaluation(rag_service, EVALUATION_SAMPLES, output_path)
        except Exception as e:
            print(f"Failed to initialize RAG service: {e}")
            print("Running in mock mode instead...")
            metrics = run_mock_evaluation()
    
    if metrics:
        print(f"\n✅ Evaluation complete!")
        print(f"   Mean Overall Score: {metrics.mean_overall:.3f}")
        print(f"   Faithfulness Pass Rate: {metrics.faithfulness_pass_rate:.1%}")


if __name__ == "__main__":
    main()
