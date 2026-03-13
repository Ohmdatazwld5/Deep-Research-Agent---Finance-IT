"""
RAG Evaluation Metrics
Implements RAGAS-inspired metrics for evaluating RAG system quality.

Metrics:
1. Faithfulness - Is the answer grounded in the retrieved context?
2. Answer Relevance - Is the answer relevant to the question?
3. Context Precision - Are the retrieved documents relevant?
4. Context Recall - Does the context contain all necessary information?
5. Answer Correctness - Is the answer factually correct?
"""

from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import re
import math
from collections import Counter


@dataclass
class MetricResult:
    """Result of a single metric evaluation"""
    score: float  # 0.0 to 1.0
    reasoning: str
    details: Dict[str, Any]


def extract_statements(text: str) -> List[str]:
    """
    Extract individual statements/claims from text.
    
    Args:
        text: Text to extract statements from
    
    Returns:
        List of statement strings
    """
    # Split by sentence boundaries
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    
    statements = []
    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) > 10:  # Filter very short fragments
            # Further split compound sentences
            parts = re.split(r'\s+(?:and|but|however|therefore|moreover)\s+', sentence, flags=re.IGNORECASE)
            for part in parts:
                part = part.strip()
                if len(part) > 10:
                    statements.append(part)
    
    return statements


def calculate_semantic_similarity(text1: str, text2: str) -> float:
    """
    Calculate semantic similarity using word overlap (Jaccard-like).
    For production, replace with embedding-based similarity.
    
    Args:
        text1: First text
        text2: Second text
    
    Returns:
        Similarity score 0.0 to 1.0
    """
    # Tokenize and normalize
    words1 = set(re.findall(r'\b\w+\b', text1.lower()))
    words2 = set(re.findall(r'\b\w+\b', text2.lower()))
    
    # Remove stopwords
    stopwords = {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 
                 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
                 'would', 'could', 'should', 'may', 'might', 'must', 'shall',
                 'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
                 'as', 'into', 'through', 'during', 'before', 'after', 'above',
                 'below', 'between', 'under', 'again', 'further', 'then', 'once',
                 'and', 'but', 'or', 'nor', 'so', 'yet', 'both', 'either', 'neither',
                 'not', 'only', 'own', 'same', 'than', 'too', 'very', 'just', 'also'}
    
    words1 = words1 - stopwords
    words2 = words2 - stopwords
    
    if not words1 or not words2:
        return 0.0
    
    # Jaccard similarity
    intersection = len(words1 & words2)
    union = len(words1 | words2)
    
    return intersection / union if union > 0 else 0.0


def faithfulness_score(
    answer: str,
    contexts: List[str],
    llm_evaluator: Optional[Any] = None
) -> MetricResult:
    """
    Evaluate faithfulness: Is every claim in the answer supported by the context?
    
    Faithfulness = (Supported Claims) / (Total Claims)
    
    Args:
        answer: Generated answer
        contexts: Retrieved context documents
        llm_evaluator: Optional LLM for advanced evaluation
    
    Returns:
        MetricResult with faithfulness score
    """
    if not answer or not contexts:
        return MetricResult(
            score=0.0,
            reasoning="Empty answer or context",
            details={"supported": 0, "total": 0}
        )
    
    # Extract claims from answer
    claims = extract_statements(answer)
    if not claims:
        return MetricResult(
            score=1.0,
            reasoning="No extractable claims in answer",
            details={"supported": 0, "total": 0}
        )
    
    # Combine all context
    full_context = " ".join(contexts).lower()
    
    # Check each claim for support
    supported_claims = 0
    claim_details = []
    
    for claim in claims:
        # Calculate similarity between claim and context
        similarity = calculate_semantic_similarity(claim, full_context)
        
        # Check for key term overlap
        claim_terms = set(re.findall(r'\b\w{4,}\b', claim.lower()))
        context_terms = set(re.findall(r'\b\w{4,}\b', full_context))
        term_overlap = len(claim_terms & context_terms) / len(claim_terms) if claim_terms else 0
        
        # Combined score - claim is supported if high similarity or term overlap
        is_supported = similarity > 0.15 or term_overlap > 0.5
        
        if is_supported:
            supported_claims += 1
        
        claim_details.append({
            "claim": claim[:100] + "..." if len(claim) > 100 else claim,
            "supported": is_supported,
            "similarity": round(similarity, 3),
            "term_overlap": round(term_overlap, 3)
        })
    
    score = supported_claims / len(claims)
    
    return MetricResult(
        score=round(score, 3),
        reasoning=f"{supported_claims}/{len(claims)} claims supported by context",
        details={
            "supported": supported_claims,
            "total": len(claims),
            "claims": claim_details
        }
    )


def answer_relevance_score(
    question: str,
    answer: str,
    llm_evaluator: Optional[Any] = None
) -> MetricResult:
    """
    Evaluate answer relevance: Does the answer address the question?
    
    Uses question-answer similarity and key concept coverage.
    
    Args:
        question: Original question
        answer: Generated answer
        llm_evaluator: Optional LLM for advanced evaluation
    
    Returns:
        MetricResult with relevance score
    """
    if not question or not answer:
        return MetricResult(
            score=0.0,
            reasoning="Empty question or answer",
            details={}
        )
    
    # Extract key concepts from question
    question_lower = question.lower()
    
    # Identify question type
    question_type = "unknown"
    if any(w in question_lower for w in ['what', 'which', 'who']):
        question_type = "factual"
    elif any(w in question_lower for w in ['why', 'how']):
        question_type = "explanatory"
    elif any(w in question_lower for w in ['compare', 'difference', 'vs']):
        question_type = "comparative"
    elif any(w in question_lower for w in ['list', 'enumerate', 'name']):
        question_type = "list"
    
    # Extract key terms from question (nouns, entities)
    question_terms = set(re.findall(r'\b[A-Z][a-z]+\b|\b\w{5,}\b', question))
    answer_terms = set(re.findall(r'\b[A-Z][a-z]+\b|\b\w{5,}\b', answer))
    
    # Calculate term coverage
    covered_terms = question_terms & answer_terms
    term_coverage = len(covered_terms) / len(question_terms) if question_terms else 0
    
    # Calculate semantic similarity
    semantic_sim = calculate_semantic_similarity(question, answer)
    
    # Answer length penalty - too short might be incomplete
    length_factor = min(1.0, len(answer) / 100)  # Expect at least 100 chars
    
    # Combined score
    score = (0.4 * term_coverage + 0.4 * semantic_sim + 0.2 * length_factor)
    
    return MetricResult(
        score=round(min(1.0, score), 3),
        reasoning=f"Question type: {question_type}, Term coverage: {len(covered_terms)}/{len(question_terms)}",
        details={
            "question_type": question_type,
            "term_coverage": round(term_coverage, 3),
            "semantic_similarity": round(semantic_sim, 3),
            "length_factor": round(length_factor, 3),
            "covered_terms": list(covered_terms)[:10]
        }
    )


def context_precision_score(
    question: str,
    contexts: List[str],
    ground_truth: Optional[str] = None
) -> MetricResult:
    """
    Evaluate context precision: Are all retrieved documents relevant?
    
    Precision@K = (Relevant Documents in Top K) / K
    
    Args:
        question: Original question
        contexts: Retrieved context documents
        ground_truth: Optional ground truth answer
    
    Returns:
        MetricResult with precision score
    """
    if not contexts:
        return MetricResult(
            score=0.0,
            reasoning="No contexts provided",
            details={"relevant": 0, "total": 0}
        )
    
    relevant_docs = 0
    doc_scores = []
    
    for i, context in enumerate(contexts):
        # Calculate relevance based on question similarity
        relevance = calculate_semantic_similarity(question, context)
        
        # Also check ground truth alignment if available
        gt_alignment = 0.0
        if ground_truth:
            gt_alignment = calculate_semantic_similarity(ground_truth, context)
        
        combined_relevance = relevance if not ground_truth else (0.6 * relevance + 0.4 * gt_alignment)
        
        is_relevant = combined_relevance > 0.1  # Threshold for relevance
        if is_relevant:
            relevant_docs += 1
        
        doc_scores.append({
            "doc_index": i,
            "relevance": round(combined_relevance, 3),
            "is_relevant": is_relevant
        })
    
    # Precision with ranking awareness (earlier docs weighted more)
    weighted_precision = 0.0
    cumulative_relevant = 0
    for i, doc in enumerate(doc_scores):
        if doc["is_relevant"]:
            cumulative_relevant += 1
            weighted_precision += cumulative_relevant / (i + 1)
    
    if relevant_docs > 0:
        weighted_precision /= relevant_docs
    
    simple_precision = relevant_docs / len(contexts)
    
    return MetricResult(
        score=round(simple_precision, 3),
        reasoning=f"{relevant_docs}/{len(contexts)} documents are relevant",
        details={
            "relevant": relevant_docs,
            "total": len(contexts),
            "weighted_precision": round(weighted_precision, 3),
            "per_document": doc_scores
        }
    )


def context_recall_score(
    contexts: List[str],
    ground_truth: str,
    llm_evaluator: Optional[Any] = None
) -> MetricResult:
    """
    Evaluate context recall: Does the context contain all information needed?
    
    Recall = (Ground Truth Statements Found in Context) / (Total Ground Truth Statements)
    
    Args:
        contexts: Retrieved context documents
        ground_truth: Ground truth answer
        llm_evaluator: Optional LLM for advanced evaluation
    
    Returns:
        MetricResult with recall score
    """
    if not contexts or not ground_truth:
        return MetricResult(
            score=0.0,
            reasoning="Empty context or ground truth",
            details={}
        )
    
    # Extract statements from ground truth
    gt_statements = extract_statements(ground_truth)
    if not gt_statements:
        return MetricResult(
            score=1.0,
            reasoning="No extractable statements in ground truth",
            details={}
        )
    
    # Combine all context
    full_context = " ".join(contexts)
    
    # Check coverage of each ground truth statement
    found_statements = 0
    statement_coverage = []
    
    for statement in gt_statements:
        similarity = calculate_semantic_similarity(statement, full_context)
        is_found = similarity > 0.15
        
        if is_found:
            found_statements += 1
        
        statement_coverage.append({
            "statement": statement[:80] + "..." if len(statement) > 80 else statement,
            "found": is_found,
            "similarity": round(similarity, 3)
        })
    
    score = found_statements / len(gt_statements)
    
    return MetricResult(
        score=round(score, 3),
        reasoning=f"{found_statements}/{len(gt_statements)} ground truth statements found in context",
        details={
            "found": found_statements,
            "total": len(gt_statements),
            "statements": statement_coverage
        }
    )


def answer_correctness_score(
    answer: str,
    ground_truth: str,
    llm_evaluator: Optional[Any] = None
) -> MetricResult:
    """
    Evaluate answer correctness: Does the answer match the ground truth?
    
    Combines:
    - Factual similarity (key terms and numbers)
    - Semantic similarity
    - F1 score of answer statements
    
    Args:
        answer: Generated answer
        ground_truth: Ground truth answer
        llm_evaluator: Optional LLM for advanced evaluation
    
    Returns:
        MetricResult with correctness score
    """
    if not answer or not ground_truth:
        return MetricResult(
            score=0.0,
            reasoning="Empty answer or ground truth",
            details={}
        )
    
    # Extract facts (numbers, percentages, dates, entities)
    fact_pattern = r'\$?\d+(?:\.\d+)?%?|\d{4}|\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b'
    
    answer_facts = set(re.findall(fact_pattern, answer))
    gt_facts = set(re.findall(fact_pattern, ground_truth))
    
    # Factual F1
    if gt_facts:
        fact_precision = len(answer_facts & gt_facts) / len(answer_facts) if answer_facts else 0
        fact_recall = len(answer_facts & gt_facts) / len(gt_facts)
        fact_f1 = 2 * fact_precision * fact_recall / (fact_precision + fact_recall) if (fact_precision + fact_recall) > 0 else 0
    else:
        fact_f1 = 1.0  # No facts to verify
    
    # Semantic similarity
    semantic_sim = calculate_semantic_similarity(answer, ground_truth)
    
    # Statement-level comparison
    answer_statements = extract_statements(answer)
    gt_statements = extract_statements(ground_truth)
    
    # Calculate statement overlap
    matched_statements = 0
    for ans_stmt in answer_statements:
        for gt_stmt in gt_statements:
            if calculate_semantic_similarity(ans_stmt, gt_stmt) > 0.3:
                matched_statements += 1
                break
    
    statement_recall = matched_statements / len(gt_statements) if gt_statements else 1.0
    statement_precision = matched_statements / len(answer_statements) if answer_statements else 1.0
    statement_f1 = 2 * statement_precision * statement_recall / (statement_precision + statement_recall) if (statement_precision + statement_recall) > 0 else 0
    
    # Combined score
    score = 0.3 * fact_f1 + 0.3 * semantic_sim + 0.4 * statement_f1
    
    return MetricResult(
        score=round(min(1.0, score), 3),
        reasoning=f"Fact F1: {fact_f1:.2f}, Semantic: {semantic_sim:.2f}, Statement F1: {statement_f1:.2f}",
        details={
            "fact_f1": round(fact_f1, 3),
            "semantic_similarity": round(semantic_sim, 3),
            "statement_f1": round(statement_f1, 3),
            "answer_facts": list(answer_facts)[:10],
            "ground_truth_facts": list(gt_facts)[:10],
            "matched_facts": list(answer_facts & gt_facts)[:10]
        }
    )


def harmonic_mean(*scores: float) -> float:
    """Calculate harmonic mean of scores (useful for combined metrics)"""
    valid_scores = [s for s in scores if s > 0]
    if not valid_scores:
        return 0.0
    return len(valid_scores) / sum(1/s for s in valid_scores)
