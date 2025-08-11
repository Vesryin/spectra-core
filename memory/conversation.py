"""
Memory management for AI conversations.

This module provides classes for managing conversation history and context
while respecting token limits and optimizing for relevant information.
"""

from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime
import json

from i_core.provider import Message, AIProvider


class MemoryEntry(BaseModel):
    """A single entry in the conversation memory."""
    
    message: Message
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the entry to a dictionary for serialization."""
        return {
            "message": {
                "role": self.message.role,
                "content": self.message.content,
                "name": self.message.name
            },
            "timestamp": self.timestamp.isoformat(),
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MemoryEntry":
        """Create a MemoryEntry from a dictionary."""
        return cls(
            message=Message(
                role=data["message"]["role"],
                content=data["message"]["content"],
                name=data["message"]["name"] if "name" in data["message"] else None
            ),
            timestamp=datetime.fromisoformat(data["timestamp"]),
            metadata=data.get("metadata", {})
        )


class ConversationMemory:
    """Manages conversation history with token budget awareness."""
    
    def __init__(
        self,
        provider: AIProvider,
        max_tokens: int = 4000,
        system_prompt: Optional[str] = None
    ):
        self.provider = provider
        self.max_tokens = max_tokens
        self.entries: List[MemoryEntry] = []
        
        # Add system prompt if provided
        if system_prompt:
            self.add_message(Message(role="system", content=system_prompt))
    
    def add_message(self, message: Message, metadata: Dict[str, Any] = None) -> None:
        """Add a message to the conversation memory."""
        self.entries.append(
            MemoryEntry(
                message=message,
                metadata=metadata or {}
            )
        )
    
    def get_messages(self, include_system: bool = True) -> List[Message]:
        """Get all messages in the conversation."""
        if include_system:
            return [entry.message for entry in self.entries]
        else:
            return [entry.message for entry in self.entries 
                   if entry.message.role != "system"]
    
    def get_messages_within_token_limit(self) -> List[Message]:
        """
        Get as many messages as possible within the token limit.
        Prioritizes system messages and recent messages.
        """
        # Always include system messages
        system_messages = [entry.message for entry in self.entries 
                          if entry.message.role == "system"]
        
        # Get non-system messages, most recent first
        other_messages = [entry.message for entry in reversed(self.entries) 
                         if entry.message.role != "system"]
        
        result = system_messages.copy()
        token_count = sum(self.provider.get_token_count(msg.content) for msg in result)
        
        # Add as many messages as possible within the token limit
        for message in other_messages:
            message_tokens = self.provider.get_token_count(message.content)
            if token_count + message_tokens <= self.max_tokens:
                result.append(message)
                token_count += message_tokens
            else:
                break
        
        return result
    
    def clear(self, keep_system: bool = True) -> None:
        """Clear the conversation memory, optionally keeping system messages."""
        if keep_system:
            self.entries = [entry for entry in self.entries 
                           if entry.message.role == "system"]
        else:
            self.entries = []
    
    def save_to_file(self, filepath: str) -> None:
        """Save the conversation memory to a JSON file."""
        with open(filepath, 'w') as f:
            json.dump({
                "entries": [entry.to_dict() for entry in self.entries],
                "max_tokens": self.max_tokens
            }, f, indent=2)
    
    @classmethod
    def load_from_file(cls, filepath: str, provider: AIProvider) -> "ConversationMemory":
        """Load conversation memory from a JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        memory = cls(provider=provider, max_tokens=data.get("max_tokens", 4000))
        memory.entries = [MemoryEntry.from_dict(entry_data) for entry_data in data["entries"]]
        
        return memory
