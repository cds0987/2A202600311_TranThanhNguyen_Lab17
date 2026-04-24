"""
Benchmark System for Multi-Memory Agent
Compares agent performance with and without memory
"""

import json
import time
from typing import List, Dict, Any
from datetime import datetime
from agent import MultiMemoryAgent


class BenchmarkSuite:
    """Runs comprehensive benchmarks comparing memory-enabled vs disabled agent"""

    def __init__(self):
        self.results = {
            "with_memory": [],
            "without_memory": [],
            "metadata": {
                "timestamp": datetime.now().isoformat(),
                "test_count": 10,
                "conversation_turns": 5
            }
        }

    def load_test_scenarios(self) -> List[Dict[str, Any]]:
        """Load test conversation scenarios"""
        return [
            {
                "name": "Preference Learning - Session 1",
                "turns": [
                    "I like Python but prefer not to use Java",
                    "Can you suggest a project for me?",
                    "What about web development?"
                ]
            },
            {
                "name": "Preference Learning - Session 2",
                "turns": [
                    "Remember I prefer Python?",
                    "Can you suggest something?",
                    "What about frameworks?"
                ]
            },
            {
                "name": "Experience Recall - Debugging",
                "turns": [
                    "I'm confused with async/await",
                    "Can you explain it better?",
                    "How do I use it?"
                ]
            },
            {
                "name": "Technical Knowledge",
                "turns": [
                    "What is REST API?",
                    "How is it different from GraphQL?",
                    "When should I use each?"
                ]
            },
            {
                "name": "Multi-turn Context",
                "turns": [
                    "I want to learn machine learning",
                    "What libraries should I use?",
                    "How do I start?"
                ]
            },
            {
                "name": "Preference Application",
                "turns": [
                    "I told you I like Python, right?",
                    "Recommend a framework",
                    "What about testing?"
                ]
            },
            {
                "name": "Experience Continuity",
                "turns": [
                    "Remember when I was confused?",
                    "Can you help again?",
                    "Show me a real example"
                ]
            },
            {
                "name": "Complex Query",
                "turns": [
                    "I want to build a web app",
                    "What tech stack fits my style?",
                    "What about databases?"
                ]
            },
            {
                "name": "Recall After Unrelated Turns",
                "turns": [
                    "Let's talk about something else",
                    "Now back to Python",
                    "Remember my preferences?"
                ]
            },
            {
                "name": "Full Memory Utilization",
                "turns": [
                    "I prefer Python for ML",
                    "Last time we discussed async",
                    "Can you combine both?"
                ]
            }
        ]

    def evaluate_response(self, response: str, query: str) -> Dict[str, float]:
        """Evaluate response quality (simplified scoring)"""
        return {
            "relevance_score": self._calculate_relevance(response, query),
            "context_utilization": self._calculate_context_utilization(response),
            "response_length": len(response.split()),
            "coherence_score": 0.8  # Simplified
        }

    def _calculate_relevance(self, response: str, query: str) -> float:
        """Simple relevance calculation based on keyword overlap"""
        query_words = set(query.lower().split())
        response_words = set(response.lower().split())
        overlap = len(query_words & response_words)
        return min(overlap / len(query_words) if query_words else 0, 1.0)

    def _calculate_context_utilization(self, response: str) -> float:
        """Calculate how much context is being utilized"""
        length = len(response.split())
        if length < 20:
            return 0.3
        elif length < 50:
            return 0.6
        else:
            return 0.9

    def run_test_scenario(self, agent: MultiMemoryAgent, scenario: Dict[str, Any],
                         scenario_idx: int) -> Dict[str, Any]:
        """Run a single test scenario"""
        scenario_results = {
            "scenario_name": scenario["name"],
            "scenario_index": scenario_idx,
            "turns": []
        }

        start_time = time.time()

        for turn_idx, query in enumerate(scenario["turns"]):
            turn_start = time.time()

            try:
                result = agent.process(query)
                response = result["response"]
            except Exception as e:
                response = f"Error: {str(e)}"

            turn_duration = time.time() - turn_start

            evaluation = self.evaluate_response(response, query)

            turn_data = {
                "turn": turn_idx,
                "query": query,
                "response_length": len(response.split()),
                "response_time_ms": turn_duration * 1000,
                "relevance_score": evaluation["relevance_score"],
                "context_utilization": evaluation["context_utilization"],
                "memory_stats": agent.get_memory_stats() if agent.use_memory else None
            }

            scenario_results["turns"].append(turn_data)

        scenario_results["total_time_ms"] = (time.time() - start_time) * 1000
        scenario_results["avg_relevance"] = (
            sum(t["relevance_score"] for t in scenario_results["turns"]) /
            len(scenario_results["turns"])
        )

        return scenario_results

    def run_benchmark(self) -> Dict[str, Any]:
        """Run complete benchmark suite"""
        print("🚀 Starting Multi-Memory Agent Benchmark")
        print("=" * 60)

        scenarios = self.load_test_scenarios()

        # Test WITH memory
        print("\n📊 Testing WITH Memory System...")
        agent_with_memory = MultiMemoryAgent(use_memory=True)

        for idx, scenario in enumerate(scenarios):
            print(f"  [{idx+1}/{len(scenarios)}] {scenario['name']}")
            result = self.run_test_scenario(agent_with_memory, scenario, idx)
            self.results["with_memory"].append(result)

        # Test WITHOUT memory
        print("\n📊 Testing WITHOUT Memory System...")
        agent_without_memory = MultiMemoryAgent(use_memory=False)

        for idx, scenario in enumerate(scenarios):
            print(f"  [{idx+1}/{len(scenarios)}] {scenario['name']}")
            result = self.run_test_scenario(agent_without_memory, scenario, idx)
            self.results["without_memory"].append(result)

        # Calculate aggregated metrics
        self._calculate_metrics()

        return self.results

    def _calculate_metrics(self) -> None:
        """Calculate aggregated metrics"""
        self.results["metrics"] = {
            "with_memory": self._aggregate_results(self.results["with_memory"]),
            "without_memory": self._aggregate_results(self.results["without_memory"])
        }

        # Calculate improvements
        with_mem = self.results["metrics"]["with_memory"]
        without_mem = self.results["metrics"]["without_memory"]

        self.results["improvements"] = {
            "relevance_improvement_percent": (
                (with_mem["avg_relevance"] - without_mem["avg_relevance"]) /
                without_mem["avg_relevance"] * 100
                if without_mem["avg_relevance"] > 0 else 0
            ),
            "response_time_improvement_percent": (
                (without_mem["avg_response_time_ms"] - with_mem["avg_response_time_ms"]) /
                without_mem["avg_response_time_ms"] * 100
                if without_mem["avg_response_time_ms"] > 0 else 0
            ),
            "context_utilization_improvement_percent": (
                (with_mem["avg_context_utilization"] - without_mem["avg_context_utilization"]) /
                without_mem["avg_context_utilization"] * 100
                if without_mem["avg_context_utilization"] > 0 else 0
            )
        }

    def _aggregate_results(self, results: List[Dict]) -> Dict[str, float]:
        """Aggregate results across all scenarios"""
        if not results:
            return {}

        all_turns = []
        for scenario in results:
            all_turns.extend(scenario["turns"])

        return {
            "scenario_count": len(results),
            "total_turns": len(all_turns),
            "avg_relevance": sum(t["relevance_score"] for t in all_turns) / len(all_turns),
            "avg_response_time_ms": sum(t["response_time_ms"] for t in all_turns) / len(all_turns),
            "avg_context_utilization": sum(t["context_utilization"] for t in all_turns) / len(all_turns),
            "total_test_time_ms": sum(s["total_time_ms"] for s in results),
            "memory_hit_rate": self._calculate_memory_hit_rate(all_turns)
        }

    def _calculate_memory_hit_rate(self, turns: List[Dict]) -> float:
        """Calculate memory hit rate"""
        memory_hits = sum(1 for t in turns if t["memory_stats"] is not None)
        return memory_hits / len(turns) if turns else 0

    def save_results(self, filepath: str = "benchmark_results.json") -> None:
        """Save results to file"""
        with open(filepath, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"\n✅ Results saved to {filepath}")

    def print_summary(self) -> None:
        """Print benchmark summary"""
        metrics = self.results.get("metrics", {})
        improvements = self.results.get("improvements", {})

        print("\n" + "=" * 60)
        print("📈 BENCHMARK SUMMARY")
        print("=" * 60)

        if metrics.get("with_memory"):
            print("\n✅ WITH MEMORY:")
            with_mem = metrics["with_memory"]
            print(f"  Average Relevance Score: {with_mem.get('avg_relevance', 0):.3f}")
            print(f"  Average Response Time: {with_mem.get('avg_response_time_ms', 0):.2f}ms")
            print(f"  Context Utilization: {with_mem.get('avg_context_utilization', 0):.3f}")
            print(f"  Memory Hit Rate: {with_mem.get('memory_hit_rate', 0):.1%}")

        if metrics.get("without_memory"):
            print("\n❌ WITHOUT MEMORY:")
            without_mem = metrics["without_memory"]
            print(f"  Average Relevance Score: {without_mem.get('avg_relevance', 0):.3f}")
            print(f"  Average Response Time: {without_mem.get('avg_response_time_ms', 0):.2f}ms")
            print(f"  Context Utilization: {without_mem.get('avg_context_utilization', 0):.3f}")

        if improvements:
            print("\n📊 IMPROVEMENTS WITH MEMORY:")
            print(f"  Relevance Improvement: {improvements.get('relevance_improvement_percent', 0):.2f}%")
            print(f"  Response Time: {improvements.get('response_time_improvement_percent', 0):.2f}%")
            print(f"  Context Utilization: {improvements.get('context_utilization_improvement_percent', 0):.2f}%")

        print("\n" + "=" * 60)


def main():
    """Main benchmark execution"""
    benchmark = BenchmarkSuite()
    results = benchmark.run_benchmark()
    benchmark.print_summary()
    benchmark.save_results()


if __name__ == "__main__":
    main()
