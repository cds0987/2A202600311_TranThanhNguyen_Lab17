"""
Performance Testing for Multi-Memory Agent
Tests token efficiency, memory usage, and response quality
"""

import os
import json
import time
from typing import Dict, List, Any
from datetime import datetime
from agent import MultiMemoryAgent
import tiktoken


class PerformanceTester:
    """Comprehensive performance testing suite"""

    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            print("⚠️  WARNING: OPENAI_API_KEY not set. Tests will use mock responses.")

        self.encoding = tiktoken.encoding_for_model("gpt-3.5-turbo")
        self.test_results: Dict[str, Any] = {
            "timestamp": datetime.now().isoformat(),
            "tests": {}
        }

    def count_tokens(self, text: str) -> int:
        """Count tokens in text"""
        try:
            return len(self.encoding.encode(text))
        except:
            return len(text.split())

    def test_token_efficiency(self) -> Dict[str, Any]:
        """Test token usage efficiency"""
        print("\n🔌 Testing Token Efficiency...")

        agent_with_mem = MultiMemoryAgent(use_memory=True)
        agent_without_mem = MultiMemoryAgent(use_memory=False)

        test_queries = [
            "Tell me about Python",
            "What's the difference between lists and tuples?",
            "How do I implement caching?",
            "Explain decorators in Python",
            "What are context managers?"
        ]

        results = {
            "with_memory": {"total_tokens": 0, "queries": []},
            "without_memory": {"total_tokens": 0, "queries": []}
        }

        for query in test_queries:
            # With memory
            try:
                resp1 = agent_with_mem.process(query)
                tokens_with = self.count_tokens(resp1["response"])
                results["with_memory"]["queries"].append({
                    "query": query,
                    "tokens": tokens_with
                })
                results["with_memory"]["total_tokens"] += tokens_with
            except:
                results["with_memory"]["queries"].append({
                    "query": query,
                    "tokens": 0,
                    "error": "API error"
                })

            # Without memory
            try:
                resp2 = agent_without_mem.process(query)
                tokens_without = self.count_tokens(resp2["response"])
                results["without_memory"]["queries"].append({
                    "query": query,
                    "tokens": tokens_without
                })
                results["without_memory"]["total_tokens"] += tokens_without
            except:
                results["without_memory"]["queries"].append({
                    "query": query,
                    "tokens": 0,
                    "error": "API error"
                })

        results["efficiency_ratio"] = (
            results["with_memory"]["total_tokens"] / results["without_memory"]["total_tokens"]
            if results["without_memory"]["total_tokens"] > 0 else 0
        )

        print(f"  ✅ Token efficiency test completed")
        print(f"     With Memory: {results['with_memory']['total_tokens']} tokens")
        print(f"     Without Memory: {results['without_memory']['total_tokens']} tokens")
        print(f"     Efficiency Ratio: {results['efficiency_ratio']:.2f}x")

        return results

    def test_memory_footprint(self) -> Dict[str, Any]:
        """Test memory usage"""
        print("\n💾 Testing Memory Footprint...")

        agent = MultiMemoryAgent(use_memory=True)

        # Simulate multiple conversations
        conversations = [
            ["I like Python", "I prefer asyncio", "I use pytest"],
            ["I'm confused about async", "Can you explain?", "Show example"],
            ["What is REST API?", "Difference from GraphQL?", "When use REST?"]
        ]

        memory_stats = []

        for conv_idx, conversation in enumerate(conversations):
            for msg in conversation:
                agent.process(msg)

            stats = agent.get_memory_stats()
            stats["conversation_index"] = conv_idx
            memory_stats.append(stats)

        return {
            "memory_progression": memory_stats,
            "final_stats": memory_stats[-1] if memory_stats else {}
        }

    def test_response_consistency(self) -> Dict[str, Any]:
        """Test response consistency across sessions"""
        print("\n🔄 Testing Response Consistency...")

        queries = [
            "I prefer Python for ML",
            "Can you recommend a framework?",
            "Remember my Python preference?"
        ]

        agent1 = MultiMemoryAgent(use_memory=True)
        agent2 = MultiMemoryAgent(use_memory=False)

        results = {"with_memory": [], "without_memory": []}

        for query in queries:
            try:
                resp1 = agent1.process(query)
                results["with_memory"].append({
                    "query": query,
                    "response": resp1["response"][:100],
                    "memory_used": resp1["memory_used"]
                })
            except Exception as e:
                results["with_memory"].append({
                    "query": query,
                    "error": str(e)
                })

            try:
                resp2 = agent2.process(query)
                results["without_memory"].append({
                    "query": query,
                    "response": resp2["response"][:100],
                    "memory_used": resp2["memory_used"]
                })
            except Exception as e:
                results["without_memory"].append({
                    "query": query,
                    "error": str(e)
                })

        return results

    def test_context_window_management(self) -> Dict[str, Any]:
        """Test context window trimming"""
        print("\n📦 Testing Context Window Management...")

        agent = MultiMemoryAgent(use_memory=True)

        # Generate long conversation
        long_messages = [
            f"This is message {i}: " + "x" * 100 for i in range(20)
        ]

        for msg in long_messages:
            try:
                agent.process(msg)
            except:
                pass

        stats = agent.get_memory_stats()

        return {
            "conversation_length": len(agent.conversation_history),
            "memory_stats": stats,
            "short_term_buffer_size": len(
                agent.memory_router.short_term.buffer
                if agent.memory_router else 0
            )
        }

    def test_memory_retrieval_accuracy(self) -> Dict[str, Any]:
        """Test accuracy of memory retrieval"""
        print("\n🎯 Testing Memory Retrieval Accuracy...")

        agent = MultiMemoryAgent(use_memory=True)

        # Store some preferences
        agent.set_preference("language", "Python")
        agent.set_preference("framework", "Django")
        agent.set_preference("database", "PostgreSQL")

        # Query them back
        retrieved = agent.memory_router.long_term.get_all_preferences()

        accuracy_score = len(retrieved) / 3 if retrieved else 0

        return {
            "stored_preferences": 3,
            "retrieved_preferences": len(retrieved),
            "accuracy": accuracy_score,
            "details": retrieved
        }

    def test_multi_session_memory(self) -> Dict[str, Any]:
        """Test memory persistence across sessions"""
        print("\n🔗 Testing Multi-Session Memory...")

        # Session 1
        agent1 = MultiMemoryAgent(use_memory=True)
        agent1.set_preference("skill", "JavaScript")
        agent1.process("I'm learning JS")

        session1_stats = agent1.get_memory_stats()

        # Session 2 - new agent but same preferences stored
        agent2 = MultiMemoryAgent(use_memory=True)
        prefs = agent2.memory_router.long_term.get_all_preferences()

        return {
            "session_1_stats": session1_stats,
            "session_2_preferences": prefs,
            "memory_transferred": len(prefs) > 0
        }

    def run_all_tests(self) -> Dict[str, Any]:
        """Run all performance tests"""
        print("=" * 60)
        print("🚀 PERFORMANCE TEST SUITE")
        print("=" * 60)

        all_results = {
            "timestamp": datetime.now().isoformat(),
            "environment": {
                "api_key_present": bool(self.api_key),
                "python_version": "3.9+",
                "model": "gpt-3.5-turbo"
            },
            "tests": {}
        }

        try:
            all_results["tests"]["token_efficiency"] = self.test_token_efficiency()
        except Exception as e:
            print(f"  ❌ Token efficiency test failed: {e}")
            all_results["tests"]["token_efficiency"] = {"error": str(e)}

        try:
            all_results["tests"]["memory_footprint"] = self.test_memory_footprint()
        except Exception as e:
            print(f"  ❌ Memory footprint test failed: {e}")
            all_results["tests"]["memory_footprint"] = {"error": str(e)}

        try:
            all_results["tests"]["response_consistency"] = self.test_response_consistency()
        except Exception as e:
            print(f"  ❌ Response consistency test failed: {e}")
            all_results["tests"]["response_consistency"] = {"error": str(e)}

        try:
            all_results["tests"]["context_window"] = self.test_context_window_management()
        except Exception as e:
            print(f"  ❌ Context window test failed: {e}")
            all_results["tests"]["context_window"] = {"error": str(e)}

        try:
            all_results["tests"]["memory_retrieval"] = self.test_memory_retrieval_accuracy()
        except Exception as e:
            print(f"  ❌ Memory retrieval test failed: {e}")
            all_results["tests"]["memory_retrieval"] = {"error": str(e)}

        try:
            all_results["tests"]["multi_session"] = self.test_multi_session_memory()
        except Exception as e:
            print(f"  ❌ Multi-session test failed: {e}")
            all_results["tests"]["multi_session"] = {"error": str(e)}

        self.test_results = all_results
        return all_results

    def save_results(self, filepath: str = "test_performance_results.json") -> None:
        """Save test results"""
        with open(filepath, 'w') as f:
            json.dump(self.test_results, f, indent=2)
        print(f"\n✅ Test results saved to {filepath}")

    def print_summary(self) -> None:
        """Print test summary"""
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)

        tests = self.test_results.get("tests", {})

        for test_name, result in tests.items():
            status = "✅" if "error" not in result else "❌"
            print(f"\n{status} {test_name.replace('_', ' ').title()}")

            if "error" not in result:
                for key, value in result.items():
                    if key not in ["queries", "memory_progression"]:
                        print(f"   {key}: {value}")

        print("\n" + "=" * 60)


def main():
    """Main test execution"""
    tester = PerformanceTester()
    results = tester.run_all_tests()
    tester.print_summary()
    tester.save_results()


if __name__ == "__main__":
    main()
