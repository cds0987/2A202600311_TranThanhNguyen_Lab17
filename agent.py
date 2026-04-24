"""
Multi-Memory LangGraph Agent
Main agent implementation with memory integration
"""

import os
from typing import Any, Dict, List, Optional
from datetime import datetime
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from memory_system import MemoryRouter, ContextWindowManager, MemoryType


class MultiMemoryAgent:
    """Main agent with integrated multi-memory system"""

    def __init__(self, model: str = "gpt-3.5-turbo", use_memory: bool = True):
        self.model = model
        self.use_memory = use_memory
        self.api_key = os.getenv("OPENAI_API_KEY")

        if not self.api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")

        self.llm = ChatOpenAI(
            model=model,
            api_key=self.api_key,
            temperature=0.7
        )

        self.memory_router = MemoryRouter() if use_memory else None
        self.context_manager = ContextWindowManager(max_tokens=4000)
        self.conversation_history: List[Dict] = []
        self.session_id = datetime.now().isoformat()

    def _build_system_prompt(self, user_preferences: Dict = None) -> str:
        base_prompt = """You are a helpful AI assistant with multi-memory capabilities.
You remember user preferences, previous conversations, and relevant facts.
Provide accurate, helpful, and personalized responses."""

        if user_preferences and self.use_memory:
            pref_str = "\n".join(
                [f"- User {k}: {v}" for k, v in user_preferences.items()]
            )
            return base_prompt + f"\n\nKnown user preferences:\n{pref_str}"

        return base_prompt

    def _retrieve_context(self, query: str) -> str:
        if not self.use_memory:
            return ""

        # Retrieve from all memory types
        retrieved_items = []
        for mem_type in MemoryType:
            items = self.memory_router.retrieve(query, mem_type)
            if items:
                retrieved_items.append(f"\n{mem_type.value}:\n{items}")

        return "".join(retrieved_items) if retrieved_items else ""

    def process(self, user_input: str) -> Dict[str, Any]:
        """Process user input and generate response"""

        # Store in short-term memory
        if self.use_memory:
            self.memory_router.short_term.add("user", user_input)

        # Build context
        context_str = self._retrieve_context(user_input)
        user_prefs = (
            self.memory_router.long_term.get_all_preferences()
            if self.use_memory else None
        )

        # Build messages
        messages = [
            SystemMessage(content=self._build_system_prompt(user_prefs))
        ]

        # Add recent conversation history
        for item in self.conversation_history[-5:]:
            if item["role"] == "user":
                messages.append(HumanMessage(content=item["content"]))
            else:
                messages.append(AIMessage(content=item["content"]))

        # Add current query
        full_query = user_input
        if context_str:
            full_query = f"Context from memory:\n{context_str}\n\nUser query: {user_input}"

        messages.append(HumanMessage(content=full_query))

        # Get response
        response = self.llm.invoke(messages)
        response_text = response.content

        # Store response
        if self.use_memory:
            self.memory_router.short_term.add("assistant", response_text)

        self.conversation_history.append({
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now().isoformat()
        })
        self.conversation_history.append({
            "role": "assistant",
            "content": response_text,
            "timestamp": datetime.now().isoformat()
        })

        return {
            "response": response_text,
            "memory_used": self.use_memory,
            "context_retrieved": context_str != "",
            "session_id": self.session_id
        }

    def set_preference(self, key: str, value: Any) -> None:
        """Store user preference in long-term memory"""
        if not self.use_memory:
            return

        self.memory_router.long_term.set_preference(key, value)
        self.memory_router.episodic.add_episode(
            "preference_set",
            f"Set preference: {key} = {value}",
            tags=["preference"]
        )

    def get_memory_stats(self) -> Dict[str, Any]:
        """Get statistics about memory usage"""
        if not self.use_memory:
            return {"message": "Memory not enabled"}

        return {
            "short_term_messages": len(self.memory_router.short_term.buffer),
            "long_term_preferences": len(
                self.memory_router.long_term.get_all_preferences()
            ),
            "episodic_episodes": len(self.memory_router.episodic.episodes),
            "semantic_facts": len(
                self.memory_router.semantic.memory
                if self.memory_router.semantic.use_mock else "N/A"
            ),
            "conversation_turns": len(self.conversation_history) // 2
        }
