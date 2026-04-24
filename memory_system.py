"""
Multi-Memory Agent Memory System
Implements 4 types of memory backends with intelligent routing
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional
from enum import Enum
import json
from pathlib import Path


class MemoryType(Enum):
    SHORT_TERM = "short_term"
    LONG_TERM = "long_term"
    EPISODIC = "episodic"
    SEMANTIC = "semantic"


class ShortTermMemory:
    """Conversation buffer memory for current session"""

    def __init__(self, max_tokens: int = 2000):
        self.buffer: List[Dict[str, str]] = []
        self.max_tokens = max_tokens
        self.token_count = 0

    def add(self, role: str, content: str) -> None:
        self.buffer.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })

    def get_context(self) -> List[Dict]:
        return self.buffer

    def clear(self) -> None:
        self.buffer = []
        self.token_count = 0


class LongTermMemory:
    """Redis-backed long-term memory for user preferences"""

    def __init__(self, use_mock: bool = True):
        self.use_mock = use_mock
        if use_mock:
            self.store: Dict[str, Any] = {}
        else:
            try:
                import redis
                self.redis_client = redis.Redis(
                    host=os.getenv("REDIS_HOST", "localhost"),
                    port=int(os.getenv("REDIS_PORT", 6379)),
                    db=int(os.getenv("REDIS_DB", 0)),
                    decode_responses=True
                )
            except Exception as e:
                print(f"Redis connection failed, using mock: {e}")
                self.use_mock = True
                self.store = {}

    def set_preference(self, key: str, value: Any, ttl: int = None) -> None:
        if self.use_mock:
            self.store[key] = {
                "value": value,
                "timestamp": datetime.now().isoformat(),
                "ttl": ttl
            }
        else:
            self.redis_client.setex(
                key, ttl or 86400, json.dumps(value)
            )

    def get_preference(self, key: str) -> Optional[Any]:
        if self.use_mock:
            if key in self.store:
                return self.store[key]["value"]
            return None
        else:
            val = self.redis_client.get(key)
            return json.loads(val) if val else None

    def get_all_preferences(self) -> Dict[str, Any]:
        if self.use_mock:
            return {k: v["value"] for k, v in self.store.items()}
        else:
            keys = self.redis_client.keys("*")
            return {k: json.loads(self.redis_client.get(k)) for k in keys}


class EpisodicMemory:
    """JSON-based episodic memory for events/episodes"""

    def __init__(self, filepath: str = "episodic_memory.json"):
        self.filepath = filepath
        self._load()

    def _load(self) -> None:
        if os.path.exists(self.filepath):
            with open(self.filepath, 'r') as f:
                self.episodes = json.load(f)
        else:
            self.episodes = []

    def _save(self) -> None:
        with open(self.filepath, 'w') as f:
            json.dump(self.episodes, f, indent=2)

    def add_episode(self, event_type: str, content: str, tags: List[str] = None) -> None:
        episode = {
            "id": len(self.episodes),
            "event_type": event_type,
            "content": content,
            "tags": tags or [],
            "timestamp": datetime.now().isoformat()
        }
        self.episodes.append(episode)
        self._save()

    def search_by_tag(self, tag: str) -> List[Dict]:
        return [ep for ep in self.episodes if tag in ep.get("tags", [])]

    def search_by_type(self, event_type: str) -> List[Dict]:
        return [ep for ep in self.episodes if ep["event_type"] == event_type]

    def get_recent_episodes(self, count: int = 5) -> List[Dict]:
        return self.episodes[-count:]


class SemanticMemory:
    """Chroma-based semantic memory for factual knowledge"""

    def __init__(self, use_mock: bool = True):
        self.use_mock = use_mock
        if not use_mock:
            try:
                import chromadb
                self.client = chromadb.HttpClient(
                    host=os.getenv("CHROMA_HOST", "localhost"),
                    port=int(os.getenv("CHROMA_PORT", 8000))
                )
                self.collection = self.client.get_or_create_collection(
                    name="semantic_memory"
                )
            except Exception as e:
                print(f"Chroma connection failed, using mock: {e}")
                self.use_mock = True

        if self.use_mock:
            self.memory: Dict[str, Dict] = {}

    def store_fact(self, fact_id: str, fact_content: str, metadata: Dict = None) -> None:
        if self.use_mock:
            self.memory[fact_id] = {
                "content": fact_content,
                "metadata": metadata or {},
                "timestamp": datetime.now().isoformat()
            }
        else:
            self.collection.add(
                ids=[fact_id],
                documents=[fact_content],
                metadatas=[metadata or {}]
            )

    def retrieve_similar(self, query: str, top_k: int = 3) -> List[Dict]:
        if self.use_mock:
            results = []
            for fact_id, data in self.memory.items():
                if any(word in data["content"].lower()
                       for word in query.lower().split()):
                    results.append({
                        "id": fact_id,
                        "content": data["content"],
                        "metadata": data["metadata"]
                    })
            return results[:top_k]
        else:
            results = self.collection.query(
                query_texts=[query],
                n_results=top_k
            )
            return results


class MemoryRouter:
    """Routes queries to appropriate memory backends based on intent"""

    def __init__(self):
        self.short_term = ShortTermMemory()
        self.long_term = LongTermMemory(use_mock=True)
        self.episodic = EpisodicMemory()
        self.semantic = SemanticMemory(use_mock=True)

    def identify_intent(self, query: str) -> MemoryType:
        query_lower = query.lower()

        # Preference indicators
        if any(word in query_lower for word in
               ["prefer", "like", "dislike", "love", "hate", "favorite"]):
            return MemoryType.LONG_TERM

        # Factual indicators
        if any(word in query_lower for word in
               ["what is", "tell me", "explain", "how does", "definition"]):
            return MemoryType.SEMANTIC

        # Experience indicators
        if any(word in query_lower for word in
               ["remember", "last time", "previously", "confused", "struggled"]):
            return MemoryType.EPISODIC

        # Default to short-term
        return MemoryType.SHORT_TERM

    def store(self, memory_type: MemoryType, key: str, value: Any,
              metadata: Dict = None) -> None:
        if memory_type == MemoryType.SHORT_TERM:
            self.short_term.add(metadata.get("role", "user"), key)
        elif memory_type == MemoryType.LONG_TERM:
            self.long_term.set_preference(key, value)
        elif memory_type == MemoryType.EPISODIC:
            self.episodic.add_episode(
                metadata.get("event_type", "general"),
                value,
                metadata.get("tags", [])
            )
        elif memory_type == MemoryType.SEMANTIC:
            self.semantic.store_fact(key, value, metadata)

    def retrieve(self, query: str, memory_type: Optional[MemoryType] = None) -> List[Dict]:
        if memory_type is None:
            memory_type = self.identify_intent(query)

        if memory_type == MemoryType.SHORT_TERM:
            return self.short_term.get_context()
        elif memory_type == MemoryType.LONG_TERM:
            return [self.long_term.get_all_preferences()]
        elif memory_type == MemoryType.EPISODIC:
            # Search by keywords in query
            results = []
            for word in query.lower().split():
                results.extend(self.episodic.search_by_tag(word))
            return results or self.episodic.get_recent_episodes()
        elif memory_type == MemoryType.SEMANTIC:
            return self.semantic.retrieve_similar(query)

        return []


class ContextWindowManager:
    """Manages context window with priority-based eviction"""

    def __init__(self, max_tokens: int = 8000):
        self.max_tokens = max_tokens
        self.current_tokens = 0
        self.priority_levels = {
            "critical": 4,
            "high": 3,
            "medium": 2,
            "low": 1
        }

    def estimate_tokens(self, text: str) -> int:
        return len(text.split())

    def trim_context(self, context_items: List[Dict],
                    target_tokens: int) -> List[Dict]:
        """Remove low-priority items until under target tokens"""
        trimmed = []
        current = 0

        # Sort by priority (highest first)
        sorted_items = sorted(
            context_items,
            key=lambda x: self.priority_levels.get(x.get("priority", "low"), 0),
            reverse=True
        )

        for item in sorted_items:
            item_tokens = self.estimate_tokens(str(item))
            if current + item_tokens <= target_tokens:
                trimmed.append(item)
                current += item_tokens
            elif item.get("priority") in ["critical", "high"]:
                trimmed.append(item)
                current += item_tokens

        return trimmed
