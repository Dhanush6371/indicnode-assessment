"""
Performance benchmarking script
Run: python backend/scripts/benchmark.py
"""
import time
import statistics
import requests
from concurrent.futures import ThreadPoolExecutor

BASE_URL = "http://localhost:8000"

TEST_QUERIES = [
    "What is phishing?",
    "How do I protect passwords?",
    "What is multi-factor authentication?",
    "Explain network security",
    "What is the 3-2-1 backup rule?"
]

def single_query(query: str) -> float:
    """Execute single query and return response time"""
    start = time.time()
    try:
        response = requests.post(
            f"{BASE_URL}/query",
            json={"query": query},
            timeout=10
        )
        elapsed = (time.time() - start) * 1000
        return elapsed if response.status_code == 200 else None
    except:
        return None

def benchmark_sequential(iterations: int = 10):
    """Benchmark sequential queries"""
    print(f"\n📊 Sequential Benchmark ({iterations} iterations)")
    print("=" * 50)
    
    times = []
    for i in range(iterations):
        query = TEST_QUERIES[i % len(TEST_QUERIES)]
        elapsed = single_query(query)
        if elapsed:
            times.append(elapsed)
            print(f"Query {i+1}: {elapsed:.0f}ms")
    
    if times:
        print(f"\nResults:")
        print(f"  Mean: {statistics.mean(times):.0f}ms")
        print(f"  Median: {statistics.median(times):.0f}ms")
        print(f"  Min: {min(times):.0f}ms")
        print(f"  Max: {max(times):.0f}ms")
        print(f"  Std Dev: {statistics.stdev(times):.0f}ms")

def benchmark_concurrent(concurrent: int = 5, total: int = 20):
    """Benchmark concurrent queries"""
    print(f"\n📊 Concurrent Benchmark ({concurrent} concurrent, {total} total)")
    print("=" * 50)
    
    queries = [TEST_QUERIES[i % len(TEST_QUERIES)] for i in range(total)]
    
    start = time.time()
    with ThreadPoolExecutor(max_workers=concurrent) as executor:
        times = list(executor.map(single_query, queries))
    total_time = (time.time() - start) * 1000
    
    times = [t for t in times if t is not None]
    
    if times:
        print(f"\nResults:")
        print(f"  Total time: {total_time:.0f}ms")
        print(f"  Throughput: {len(times) / (total_time / 1000):.2f} queries/sec")
        print(f"  Mean latency: {statistics.mean(times):.0f}ms")
        print(f"  P95 latency: {sorted(times)[int(len(times) * 0.95)]:.0f}ms")

if __name__ == "__main__":
    print("🚀 Performance Benchmark Suite")
    
    try:
        # Check if server is running
        requests.get(f"{BASE_URL}/health", timeout=2)
        
        benchmark_sequential(10)
        benchmark_concurrent(5, 20)
        
        print("\n✅ Benchmark complete!")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to backend")
        print("Make sure backend is running: uvicorn backend.app:app --reload")
