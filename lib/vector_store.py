"""Vector Store Manager for ChromaDB - handles database operations and semantic search."""

import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

import chromadb
from chromadb.utils import embedding_functions

logger = logging.getLogger(__name__)


class VectorStoreManager:
    """
    Manages ChromaDB vector store operations for game data.

    Handles creation, persistence, and querying of vector embeddings.
    """

    def __init__(
        self,
        db_path: str = "chromadb",
        collection_name: str = "udaplay",
        embedding_model: str = "default"
    ):
        """
        Initialize vector store manager.

        Args:
            db_path: Path to ChromaDB persistent storage
            collection_name: Name of the collection
            embedding_model: Embedding model to use
        """
        self.db_path = db_path
        self.collection_name = collection_name

        # Create persistent client
        self.client = chromadb.PersistentClient(path=db_path)

        # Set up embedding function
        self.embedding_fn = embedding_functions.DefaultEmbeddingFunction()

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"}
        )

        logger.info(f"Vector store initialized: {db_path}/{collection_name}")

    def add_games(self, games: List[Dict[str, Any]]) -> int:
        """
        Add games to the vector store.

        Args:
            games: List of game dictionaries

        Returns:
            Number of games added
        """
        if not games:
            logger.warning("No games provided to add")
            return 0

        documents = []
        ids = []
        metadatas = []

        for game in games:
            game_id = str(game.get("id", ""))
            if not game_id:
                logger.warning(f"Game missing id: {game}")
                continue

            # Create document text combining all fields
            doc_text = self._create_document_text(game)

            # Prepare metadata (store as strings for ChromaDB)
            metadata = {
                "title": game.get("title", ""),
                "release_date": game.get("release_date", ""),
                "developer": game.get("developer", ""),
                "publisher": game.get("publisher", ""),
                "platforms": json.dumps(game.get("platform", [])),
                "genres": json.dumps(game.get("genre", [])),
                "rating": str(game.get("rating", "")),
            }

            documents.append(doc_text)
            ids.append(game_id)
            metadatas.append(metadata)

        if documents:
            self.collection.add(
                documents=documents,
                ids=ids,
                metadatas=metadatas
            )
            logger.info(f"Added {len(documents)} games to vector store")
            return len(documents)

        return 0

    def search(
        self,
        query: str,
        top_k: int = 5
    ) -> List[Tuple[str, float, Dict[str, Any]]]:
        """
        Search for games using semantic similarity.

        Args:
            query: Search query
            top_k: Number of results to return

        Returns:
            List of (title, distance, metadata) tuples
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k
            )

            # Format results
            formatted_results = []
            if results and results["documents"] and len(results["documents"]) > 0:
                docs = results["documents"][0]
                distances = results["distances"][0] if results.get("distances") else [0] * len(docs)
                metadatas = results["metadatas"][0] if results.get("metadatas") else [{}] * len(docs)

                for doc, distance, metadata in zip(docs, distances, metadatas):
                    # Convert distance to similarity score (cosine similarity)
                    similarity = 1 - distance
                    formatted_results.append((doc, similarity, metadata))

            logger.info(f"Search for '{query}' returned {len(formatted_results)} results")
            return formatted_results

        except Exception as e:
            logger.error(f"Search error: {e}")
            return []

    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the collection.

        Returns:
            Dictionary with collection statistics
        """
        try:
            count = self.collection.count()
            return {
                "collection_name": self.collection_name,
                "total_documents": count,
                "db_path": self.db_path
            }
        except Exception as e:
            logger.error(f"Error getting collection stats: {e}")
            return {}

    def clear_collection(self) -> None:
        """Clear all documents from the collection."""
        try:
            count = self.collection.count()
            if count > 0:
                # Get all ids and delete them
                ids = self.collection.get()["ids"]
                self.collection.delete(ids=ids)
                logger.info(f"Cleared {count} documents from collection")
        except Exception as e:
            logger.error(f"Error clearing collection: {e}")

    @staticmethod
    def _create_document_text(game: Dict[str, Any]) -> str:
        """
        Create a text document from game data for embedding.

        Args:
            game: Game dictionary

        Returns:
            Formatted document text
        """
        parts = [
            f"Title: {game.get('title', '')}",
            f"Release Date: {game.get('release_date', '')}",
            f"Developer: {game.get('developer', '')}",
            f"Publisher: {game.get('publisher', '')}",
            f"Platforms: {', '.join(game.get('platform', []))}",
            f"Genres: {', '.join(game.get('genre', []))}",
            f"Rating: {game.get('rating', 'N/A')}",
            f"Description: {game.get('description', '')}",
        ]
        return "\n".join(parts)

    @staticmethod
    def load_games_from_json(filepath: str) -> List[Dict[str, Any]]:
        """
        Load games from JSON file.

        Args:
            filepath: Path to JSON file

        Returns:
            List of game dictionaries
        """
        try:
            path = Path(filepath)
            if not path.exists():
                logger.error(f"File not found: {filepath}")
                return []

            with open(path, "r") as f:
                games = json.load(f)

            logger.info(f"Loaded {len(games)} games from {filepath}")
            return games

        except Exception as e:
            logger.error(f"Error loading games: {e}")
            return []
