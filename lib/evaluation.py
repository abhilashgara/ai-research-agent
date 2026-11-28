"""Evaluation Metrics - Assess retrieval quality and answer relevance."""

import logging
from typing import List, Tuple, Dict, Any

logger = logging.getLogger(__name__)


class EvaluationMetrics:
    """
    Evaluate the quality of retrieved results.

    Assesses relevance, similarity scores, and determines if results meet criteria.
    """

    def __init__(
        self,
        min_similarity: float = 0.6,
        min_results: int = 1
    ):
        """
        Initialize evaluation metrics.

        Args:
            min_similarity: Minimum similarity score to consider relevant (0-1)
            min_results: Minimum number of results to consider retrieval successful
        """
        self.min_similarity = min_similarity
        self.min_results = min_results

    def evaluate_retrieval(
        self,
        results: List[Tuple[str, float, Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """
        Evaluate quality of retrieval results.

        Args:
            results: List of (document, similarity, metadata) tuples

        Returns:
            Dictionary with evaluation metrics
        """
        if not results:
            return {
                "quality": "poor",
                "confidence": 0.0,
                "is_good": False,
                "reason": "No results retrieved",
                "result_count": 0,
                "avg_similarity": 0.0,
                "top_similarity": 0.0
            }

        similarities = [score for _, score, _ in results]
        avg_similarity = sum(similarities) / len(similarities)
        top_similarity = max(similarities)

        # Determine if results are good enough
        is_good = (
            len(results) >= self.min_results and
            top_similarity >= self.min_similarity
        )

        if is_good:
            quality = "excellent" if top_similarity >= 0.85 else "good"
            reason = f"Retrieved {len(results)} relevant results"
        else:
            if len(results) == 0:
                quality = "poor"
                reason = "No results found"
            elif top_similarity < self.min_similarity:
                quality = "poor"
                reason = f"Low similarity score: {top_similarity:.2f}"
            else:
                quality = "fair"
                reason = f"Limited results but sufficient relevance"

        # Calculate confidence (0-1)
        confidence = min(top_similarity, 1.0)

        return {
            "quality": quality,
            "confidence": confidence,
            "is_good": is_good,
            "reason": reason,
            "result_count": len(results),
            "avg_similarity": avg_similarity,
            "top_similarity": top_similarity
        }

    def should_fallback_to_web(
        self,
        evaluation: Dict[str, Any]
    ) -> bool:
        """
        Determine if should fall back to web search.

        Args:
            evaluation: Evaluation result dictionary

        Returns:
            True if should use web search fallback
        """
        return not evaluation.get("is_good", False)

    @staticmethod
    def format_evaluation_report(evaluation: Dict[str, Any]) -> str:
        """
        Format evaluation metrics as readable report.

        Args:
            evaluation: Evaluation result dictionary

        Returns:
            Formatted report string
        """
        report = [
            f"📊 Retrieval Evaluation",
            f"  Quality: {evaluation.get('quality', 'unknown').upper()}",
            f"  Confidence: {evaluation.get('confidence', 0):.1%}",
            f"  Results Found: {evaluation.get('result_count', 0)}",
            f"  Top Similarity: {evaluation.get('top_similarity', 0):.2f}",
            f"  Reason: {evaluation.get('reason', 'Unknown')}"
        ]
        return "\n".join(report)
