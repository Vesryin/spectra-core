"""
Enhanced memory system with vector storage and retrieval capabilities.

This module extends the basic conversation memory with semantic
search capabilities using vector embeddings.
"""

from typing import List, Dict, Any, Optional, Union, Tuple
import numpy as np
from datetime import datetime
import json
from pathlib import Path
import os

from i_core.provider import Message, AIProvider
from memory.conversation import ConversationMemory, MemoryEntry


class VectorEntry(MemoryEntry):
    """A memory entry with associated vector embedding."""
    
    embedding: Optional[List[float]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the entry to a dictionary for serialization."""
        data = super().to_dict()
        if self.embedding is not None:
            data["embedding"] = self.embedding
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VectorEntry":
        """Create a VectorEntry from a dictionary."""
        entry = super().from_dict(data)
        if "embedding" in data:
            entry.embedding = data["embedding"]
        return entry


class VectorMemory(ConversationMemory):
    """
    Enhanced memory system with semantic search capabilities.
    
    This class extends ConversationMemory to store vector embeddings
    for each message and enables semantic search across the memory.
    """
    
    def __init__(
        self,
        provider: AIProvider,
        embedder: Any,  # This would typically be an embedding model
        max_tokens: int = 4000,
        system_prompt: Optional[str] = None
    ):
        """
        Initialize the vector memory.
        
        Args:
            provider: An AIProvider instance for token counting and generation
            embedder: An object with an embed_text method for creating embeddings
            max_tokens: Maximum token budget for context window
            system_prompt: Optional system prompt to initialize memory
        """
        super().__init__(provider, max_tokens, system_prompt)
        self.embedder = embedder
        self.entries: List[VectorEntry] = []  # Override entries type
    
    def add_message(self, message: Message, metadata: Dict[str, Any] = None) -> None:
        """
        Add a message to the conversation memory with vector embedding.
        
        Args:
            message: The message to add
            metadata: Optional metadata to associate with the message
        """
        # Create vector embedding for the message
        embedding = self.embedder.embed_text(message.content)
        
        # Create and add the entry
        self.entries.append(
            VectorEntry(
                message=message,
                metadata=metadata or {},
                embedding=embedding
            )
        )
    
    def search_similar(
        self, 
        query: str, 
        top_k: int = 5,
        exclude_system: bool = True
    ) -> List[Tuple[VectorEntry, float]]:
        """
        Find messages that are semantically similar to the query.
        
        Args:
            query: The search query
            top_k: Number of results to return
            exclude_system: Whether to exclude system messages from search
            
        Returns:
            List of (entry, similarity_score) tuples
        """
        # Get query embedding
        query_embedding = self.embedder.embed_text(query)
        
        # Filter entries
        candidates = []
        for entry in self.entries:
            if exclude_system and entry.message.role == "system":
                continue
                
            if entry.embedding is None:
                # Just in case there are entries without embeddings
                entry.embedding = self.embedder.embed_text(entry.message.content)
                
            candidates.append(entry)
        
        # Compute similarities using cosine similarity
        similarities = []
        for entry in candidates:
            similarity = self._cosine_similarity(
                query_embedding, 
                entry.embedding
            )
            similarities.append((entry, similarity))
        
        # Sort by similarity (highest first) and return top_k
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Compute cosine similarity between two vectors."""
        vec1_array = np.array(vec1)
        vec2_array = np.array(vec2)
        
        dot_product = np.dot(vec1_array, vec2_array)
        norm_vec1 = np.linalg.norm(vec1_array)
        norm_vec2 = np.linalg.norm(vec2_array)
        
        return dot_product / (norm_vec1 * norm_vec2)
    
    def save_to_file(self, filepath: str) -> None:
        """Save the vector memory to a file."""
        with open(filepath, 'w') as f:
            json.dump({
                "entries": [entry.to_dict() for entry in self.entries],
                "max_tokens": self.max_tokens
            }, f, indent=2)
    
    @classmethod
    def load_from_file(
        cls, 
        filepath: str, 
        provider: AIProvider,
        embedder: Any
    ) -> "VectorMemory":
        """Load vector memory from a file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        memory = cls(
            provider=provider,
            embedder=embedder,
            max_tokens=data.get("max_tokens", 4000)
        )
        
        # Convert entries from dict to VectorEntry objects
        memory.entries = [VectorEntry.from_dict(entry_data) 
                         for entry_data in data["entries"]]
        
        return memory


class SimpleEmbedder:
    """
    A simple embedder class that uses the OpenAI embedding API.
    
    Note: This is a minimal implementation. In practice, you'd want to
    handle caching, batching, and other optimizations.
    """
    
    def __init__(self, api_key: str, model: str = "text-embedding-ada-002"):
        """
        Initialize the embedder.
        
        Args:
            api_key: OpenAI API key
            model: OpenAI embedding model name
        """
        import openai
        self.client = openai.OpenAI(api_key=api_key)
        self.model = model
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embeddings for the given text.
        
        Args:
            text: Text to embed
            
        Returns:
            Vector embedding as a list of floats
        """
        response = self.client.embeddings.create(
            model=self.model,
            input=text
        )
        
        return response.data[0].embedding
