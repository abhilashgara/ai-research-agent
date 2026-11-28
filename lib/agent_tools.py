"""Agent Tools - Core tools for the RAG agent workflow."""

import logging
import json
from typing import List, Dict, Any, Tuple, Optional

from .vector_store import VectorStoreManager
from .evaluation import EvaluationMetrics
from .web_search import TavilySearchClient

logger = logging.getLogger(__name__)


class GameRetriever:
    """Tool for retrieving game information from vector database."""

    def __init__(self, vector_store: VectorStoreManager):
        """
        Initialize game retriever.

        Args:
            vector_store: VectorStoreManager instance
        """
        self.vector_store = vector_store

    def retrieve(
        self,
        query: str,
        top_k: int = 5
    ) -> List[Tuple[str, float, Dict[str, Any]]]:
        """
        Retrieve games matching the query.

        Args:
            query: Search query
            top_k: Number of results

        Returns:
            List of (document, similarity, metadata) tuples
        """
        logger.info(f"🔍 Retrieving results for: {query}")
        results = self.vector_store.search(query, top_k=top_k)
        logger.info(f"✓ Retrieved {len(results)} results")
        return results

    @staticmethod
    def format_results(
        results: List[Tuple[str, float, Dict[str, Any]]]
    ) -> str:
        """
        Format retrieval results for display.

        Args:
            results: Retrieved results

        Returns:
            Formatted string
        """
        if not results:
            return "No results found in database."

        formatted = []
        for i, (doc, similarity, metadata) in enumerate(results, 1):
            title = metadata.get("title", "Unknown")
            formatted.append(f"{i}. {title} (similarity: {similarity:.2f})")

        return "\n".join(formatted)


class ResultEvaluator:
    """Tool for evaluating retrieval quality."""

    def __init__(self, min_similarity: float = 0.6):
        """
        Initialize result evaluator.

        Args:
            min_similarity: Minimum similarity threshold
        """
        self.evaluator = EvaluationMetrics(min_similarity=min_similarity)

    def evaluate(
        self,
        results: List[Tuple[str, float, Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """
        Evaluate retrieval results.

        Args:
            results: Retrieved results to evaluate

        Returns:
            Evaluation metrics dictionary
        """
        logger.info("📊 Evaluating retrieval quality...")
        evaluation = self.evaluator.evaluate_retrieval(results)

        # Log evaluation
        report = self.evaluator.format_evaluation_report(evaluation)
        logger.info(report)

        return evaluation

    @staticmethod
    def should_use_web_search(evaluation: Dict[str, Any]) -> bool:
        """
        Determine if web search fallback is needed.

        Args:
            evaluation: Evaluation results

        Returns:
            True if should use web search
        """
        return not evaluation.get("is_good", False)


class WebSearchTool:
    """Tool for web search fallback."""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize web search tool.

        Args:
            api_key: Tavily API key
        """
        self.search_client = TavilySearchClient(api_key=api_key)

    def search(
        self,
        query: str,
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Perform web search.

        Args:
            query: Search query
            max_results: Maximum results

        Returns:
            List of search results
        """
        if not self.search_client.is_available():
            logger.warning("⚠️ Web search not available (API key not configured)")
            return []

        logger.info(f"🌐 Searching web for: {query}")
        results = self.search_client.search(query, max_results=max_results)
        logger.info(f"✓ Found {len(results)} web results")
        return results

    @staticmethod
    def format_web_results(results: List[Dict[str, Any]]) -> str:
        """
        Format web search results.

        Args:
            results: Web search results

        Returns:
            Formatted string
        """
        if not results:
            return "No web results found."

        formatted = []
        for i, result in enumerate(results, 1):
            title = result.get("title", "Unknown")
            url = result.get("url", "")
            snippet = result.get("snippet", "")

            formatted.append(f"{i}. {title}")
            if url:
                formatted.append(f"   Source: {url}")
            if snippet:
                formatted.append(f"   {snippet[:200]}...")

        return "\n".join(formatted)


class AgentState:
    """Maintains agent conversation state."""

    def __init__(self):
        """Initialize agent state."""
        self.query: Optional[str] = None
        self.retrieval_results: List[Tuple[str, float, Dict[str, Any]]] = []
        self.evaluation: Optional[Dict[str, Any]] = None
        self.web_results: List[Dict[str, Any]] = []
        self.final_answer: Optional[str] = None
        self.sources: List[str] = []
        self.used_fallback: bool = False

    def to_dict(self) -> Dict[str, Any]:
        """Convert state to dictionary."""
        return {
            "query": self.query,
            "retrieval_count": len(self.retrieval_results),
            "evaluation_quality": self.evaluation.get("quality") if self.evaluation else None,
            "web_results_count": len(self.web_results),
            "used_fallback": self.used_fallback,
            "sources": self.sources
        }

    def reset(self) -> None:
        """Reset state for new query."""
        self.query = None
        self.retrieval_results = []
        self.evaluation = None
        self.web_results = []
        self.final_answer = None
        self.sources = []
        self.used_fallback = False
