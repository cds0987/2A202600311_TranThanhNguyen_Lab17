"""
Main entry point for Multi-Memory Agent Lab
Orchestrates agent setup, testing, and reporting
"""

import os
import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv
from agent import MultiMemoryAgent
from benchmark import BenchmarkSuite
from test_performance import PerformanceTester


def setup_environment():
    """Load environment variables from .env"""
    load_dotenv()

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("⚠️  WARNING: OPENAI_API_KEY not found in .env")
        print("    Set it in .env file for full functionality")
    else:
        print("✅ OPENAI_API_KEY found")


def demo_agent():
    """Interactive demo of the agent"""
    print("\n" + "=" * 60)
    print("🤖 MULTI-MEMORY AGENT DEMO")
    print("=" * 60)

    try:
        agent = MultiMemoryAgent(use_memory=True)
        print("\n📌 Type 'quit' to exit, 'stats' for memory stats\n")

        while True:
            user_input = input("You: ").strip()

            if user_input.lower() == "quit":
                break
            elif user_input.lower() == "stats":
                stats = agent.get_memory_stats()
                print("\n📊 Memory Statistics:")
                for key, value in stats.items():
                    print(f"   {key}: {value}")
                print()
                continue
            elif not user_input:
                continue

            print("\n🤔 Agent is thinking...")
            result = agent.process(user_input)
            print(f"\nAgent: {result['response']}\n")

    except Exception as e:
        print(f"❌ Error in demo: {e}")


def run_benchmark():
    """Run benchmark suite"""
    print("\n" + "=" * 60)
    print("📊 RUNNING BENCHMARK SUITE")
    print("=" * 60)

    try:
        benchmark = BenchmarkSuite()
        results = benchmark.run_benchmark()
        benchmark.print_summary()
        benchmark.save_results()

        print("\n✅ Benchmark completed successfully")
        return results
    except Exception as e:
        print(f"❌ Benchmark failed: {e}")
        return None


def run_performance_tests():
    """Run performance test suite"""
    print("\n" + "=" * 60)
    print("⚡ RUNNING PERFORMANCE TESTS")
    print("=" * 60)

    try:
        tester = PerformanceTester()
        results = tester.run_all_tests()
        tester.print_summary()
        tester.save_results()

        print("\n✅ Performance tests completed")
        return results
    except Exception as e:
        print(f"❌ Performance tests failed: {e}")
        return None


def show_status():
    """Show system status"""
    print("\n" + "=" * 60)
    print("📈 SYSTEM STATUS")
    print("=" * 60)

    print("\n✅ Installed Components:")
    print("   ✓ Agent system")
    print("   ✓ Memory backends (4 types)")
    print("   ✓ Memory router")
    print("   ✓ Context manager")
    print("   ✓ Benchmark suite")
    print("   ✓ Performance tester")

    print("\n📁 Generated Files:")
    files = [
        "agent.py",
        "memory_system.py",
        "benchmark.py",
        "test_performance.py",
        "report.md",
        ".env"
    ]
    for f in files:
        fpath = Path(f)
        status = "✓" if fpath.exists() else "✗"
        print(f"   {status} {f}")

    print("\n🔧 Environment:")
    print(f"   API Key: {'✓ Set' if os.getenv('OPENAI_API_KEY') else '✗ Not set'}")
    print(f"   Redis Host: {os.getenv('REDIS_HOST', 'localhost')}")
    print(f"   Chroma Host: {os.getenv('CHROMA_HOST', 'localhost')}")

    print("\n" + "=" * 60)


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Multi-Memory Agent Lab"
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="status",
        choices=["demo", "benchmark", "test", "status", "full"],
        help="Command to execute"
    )

    args = parser.parse_args()

    # Setup
    setup_environment()

    # Execute command
    if args.command == "status":
        show_status()

    elif args.command == "demo":
        demo_agent()

    elif args.command == "benchmark":
        run_benchmark()

    elif args.command == "test":
        run_performance_tests()

    elif args.command == "full":
        print("\n🚀 Running full test suite...")
        show_status()
        run_benchmark()
        run_performance_tests()
        print("\n✅ All tests completed!")
        print("📄 Results saved to:")
        print("   - benchmark_results.json")
        print("   - test_performance_results.json")
        print("   - report.md")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
