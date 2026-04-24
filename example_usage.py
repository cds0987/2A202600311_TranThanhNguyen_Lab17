"""
Example Usage of Multi-Memory Agent
Demonstrates key features and capabilities
"""

import os
from dotenv import load_dotenv
from agent import MultiMemoryAgent

# Load environment
load_dotenv()


def example_1_basic_usage():
    """Example 1: Basic agent usage"""
    print("\n" + "=" * 60)
    print("EXAMPLE 1: Basic Agent Usage")
    print("=" * 60)

    agent = MultiMemoryAgent(use_memory=True)

    # Single query
    result = agent.process("What is Python?")
    print(f"\nQuery: What is Python?")
    print(f"Response: {result['response'][:200]}...")
    print(f"Memory Used: {result['memory_used']}")


def example_2_preference_learning():
    """Example 2: Preference learning across turns"""
    print("\n" + "=" * 60)
    print("EXAMPLE 2: Preference Learning")
    print("=" * 60)

    agent = MultiMemoryAgent(use_memory=True)

    # Session 1: Learn preferences
    print("\n📌 Session 1: Learning Preferences")
    print("-" * 40)

    queries = [
        "I prefer Python over Java",
        "I like using async/await",
        "Django is my favorite framework"
    ]

    for query in queries:
        result = agent.process(query)
        print(f"\nUser: {query}")
        print(f"Agent: {result['response'][:150]}...")

    # Show what was learned
    print("\n📊 Learned Preferences:")
    prefs = agent.memory_router.long_term.get_all_preferences()
    for key, value in prefs.items():
        print(f"   • {key}: {value}")

    # Session 2: Apply preferences
    print("\n\n📌 Session 2: Applying Preferences")
    print("-" * 40)

    agent2 = MultiMemoryAgent(use_memory=True)
    # Simulate loading previous preferences
    for key, value in prefs.items():
        agent2.set_preference(key, value)

    query = "Can you recommend a backend framework?"
    result = agent2.process(query)
    print(f"\nUser: {query}")
    print(f"Agent: {result['response'][:200]}...")
    print("\n✅ Agent recalled preferences!")


def example_3_multi_turn_conversation():
    """Example 3: Multi-turn conversation with context"""
    print("\n" + "=" * 60)
    print("EXAMPLE 3: Multi-Turn Conversation")
    print("=" * 60)

    agent = MultiMemoryAgent(use_memory=True)

    conversation = [
        "I'm learning machine learning",
        "What libraries should I use?",
        "Can you explain neural networks?",
        "How do I implement one?",
        "What about training strategies?"
    ]

    print("\n🔄 Conversation Flow:")
    print("-" * 40)

    for i, msg in enumerate(conversation, 1):
        result = agent.process(msg)
        print(f"\nTurn {i}:")
        print(f"  User: {msg}")
        print(f"  Agent: {result['response'][:150]}...")

    # Show conversation history
    print("\n📜 Conversation History (Short-term Memory):")
    history = agent.memory_router.short_term.get_context()
    for item in history[-4:]:  # Last 2 turns
        print(f"  [{item['role'].upper()}] {item['content'][:80]}...")


def example_4_memory_statistics():
    """Example 4: Inspecting memory statistics"""
    print("\n" + "=" * 60)
    print("EXAMPLE 4: Memory Statistics")
    print("=" * 60)

    agent = MultiMemoryAgent(use_memory=True)

    # Populate agent with data
    queries = [
        "I like Python programming",
        "What's async/await?",
        "Tell me about decorators",
        "How do I use context managers?"
    ]

    for query in queries:
        agent.process(query)
        agent.set_preference("language", "Python")
        agent.episodic.add_episode("learning", query, ["python", "learning"])

    # Get statistics
    stats = agent.get_memory_stats()

    print("\n📊 Memory Statistics:")
    print("-" * 40)
    for key, value in stats.items():
        print(f"  {key}: {value}")

    print("\n🎯 Memory Breakdown:")
    print(f"  Short-term Messages: {len(agent.memory_router.short_term.buffer)}")
    print(f"  Long-term Preferences: {len(agent.memory_router.long_term.get_all_preferences())}")
    print(f"  Episodic Episodes: {len(agent.memory_router.episodic.episodes)}")


def example_5_comparison_with_without_memory():
    """Example 5: Compare agent with/without memory"""
    print("\n" + "=" * 60)
    print("EXAMPLE 5: With vs Without Memory Comparison")
    print("=" * 60)

    # Agent WITH memory
    print("\n✅ AGENT WITH MEMORY")
    print("-" * 40)
    agent_with = MultiMemoryAgent(use_memory=True)

    agent_with.set_preference("language", "Python")
    agent_with.set_preference("framework", "FastAPI")

    query = "What framework should I use for a REST API?"
    result_with = agent_with.process(query)

    print(f"Query: {query}")
    print(f"Response: {result_with['response'][:200]}...")
    print(f"Memory Applied: {result_with['memory_used']}")
    print(f"Context Retrieved: {result_with['context_retrieved']}")

    # Agent WITHOUT memory
    print("\n\n❌ AGENT WITHOUT MEMORY")
    print("-" * 40)
    agent_without = MultiMemoryAgent(use_memory=False)

    result_without = agent_without.process(query)

    print(f"Query: {query}")
    print(f"Response: {result_without['response'][:200]}...")
    print(f"Memory Applied: {result_without['memory_used']}")
    print(f"Context Retrieved: {result_without['context_retrieved']}")

    print("\n📊 Comparison:")
    print(f"  With Memory: More personalized, references preferences")
    print(f"  Without Memory: Generic, forgets user preferences")


def example_6_episodic_memory():
    """Example 6: Using episodic memory"""
    print("\n" + "=" * 60)
    print("EXAMPLE 6: Episodic Memory (Events)")
    print("=" * 60)

    agent = MultiMemoryAgent(use_memory=True)

    # Log some experiences
    print("\n📝 Recording Episodes:")
    print("-" * 40)

    episodes = [
        ("struggle", "User confused about async/await patterns", ["async", "confusion"]),
        ("learning", "User studied decorators and understood them", ["decorators", "success"]),
        ("error", "User encountered memory error", ["debugging", "error"]),
    ]

    for event_type, content, tags in episodes:
        agent.episodic.add_episode(event_type, content, tags)
        print(f"  ✓ Logged: {event_type} - {content[:40]}...")

    # Retrieve episodes
    print("\n🔍 Searching Episodes:")
    print("-" * 40)

    results = agent.episodic.search_by_tag("async")
    print(f"Episodes tagged 'async': {len(results)}")
    for ep in results:
        print(f"  • [{ep['event_type']}] {ep['content']}")

    print("\n📚 Recent Episodes:")
    recent = agent.episodic.get_recent_episodes(2)
    for ep in recent:
        print(f"  • [{ep['event_type']}] {ep['content'][:60]}...")


def example_7_context_window_management():
    """Example 7: Context window management"""
    print("\n" + "=" * 60)
    print("EXAMPLE 7: Context Window Management")
    print("=" * 60)

    from memory_system import ContextWindowManager

    manager = ContextWindowManager(max_tokens=1000)

    print("\n📦 Context Trimming Demonstration:")
    print("-" * 40)

    context_items = [
        {"content": "User prefers Python", "priority": "critical", "tokens": 100},
        {"content": "Recent conversation turn 1", "priority": "high", "tokens": 200},
        {"content": "Recent conversation turn 2", "priority": "high", "tokens": 150},
        {"content": "Old conversation turn", "priority": "medium", "tokens": 300},
        {"content": "Very old context", "priority": "low", "tokens": 400},
    ]

    print(f"\nTotal context: {sum(item['tokens'] for item in context_items)} tokens")
    print(f"Target: {900} tokens")

    trimmed = manager.trim_context(context_items, 900)

    print(f"\nTrimmed context: {sum(item['tokens'] for item in trimmed)} tokens")
    print(f"Items kept: {len(trimmed)}/{len(context_items)}")

    for item in trimmed:
        print(f"  ✓ {item['priority'].upper()}: {item['content'][:40]}... ({item['tokens']}t)")


def example_8_intent_classification():
    """Example 8: Intent classification for routing"""
    print("\n" + "=" * 60)
    print("EXAMPLE 8: Intent Classification & Routing")
    print("=" * 60)

    agent = MultiMemoryAgent(use_memory=True)

    test_queries = [
        "I like Python and Django",  # Preference
        "What is REST API?",  # Factual
        "Remember when I was confused?",  # Experience
        "Tell me a joke",  # Conversational
    ]

    print("\n🧭 Intent Detection:")
    print("-" * 40)

    for query in test_queries:
        intent = agent.memory_router.identify_intent(query)
        print(f"\nQuery: {query}")
        print(f"Detected Intent: {intent.value}")
        print(f"→ Routes to: {intent.value.replace('_', ' ').title()} Memory")


def main():
    """Run all examples"""
    print("\n" + "=" * 60)
    print("MULTI-MEMORY AGENT - USAGE EXAMPLES")
    print("=" * 60)

    try:
        example_1_basic_usage()
    except Exception as e:
        print(f"⚠️  Example 1 error: {e}")

    try:
        example_2_preference_learning()
    except Exception as e:
        print(f"⚠️  Example 2 error: {e}")

    try:
        example_3_multi_turn_conversation()
    except Exception as e:
        print(f"⚠️  Example 3 error: {e}")

    try:
        example_4_memory_statistics()
    except Exception as e:
        print(f"⚠️  Example 4 error: {e}")

    try:
        example_5_comparison_with_without_memory()
    except Exception as e:
        print(f"⚠️  Example 5 error: {e}")

    try:
        example_6_episodic_memory()
    except Exception as e:
        print(f"⚠️  Example 6 error: {e}")

    try:
        example_7_context_window_management()
    except Exception as e:
        print(f"⚠️  Example 7 error: {e}")

    try:
        example_8_intent_classification()
    except Exception as e:
        print(f"⚠️  Example 8 error: {e}")

    print("\n" + "=" * 60)
    print("✅ Examples completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
