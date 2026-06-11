import requests
import time
import sys

if len(sys.argv) < 2:
    print("Usage: python benchmark.py <RPC_URL>")
    sys.exit(1)

RPC_URL = sys.argv[1]

payload = {
    "jsonrpc": "2.0",
    "method": "eth_blockNumber",
    "params": [],
    "id": 1
}

session = requests.Session()

latencies = []

# warm-up
session.post(RPC_URL, json=payload, timeout=10)

for _ in range(100):
    start = time.perf_counter()
    r = session.post(RPC_URL, json=payload, timeout=10)
    r.raise_for_status()
    end = time.perf_counter()

    latencies.append((end - start) * 1000)

avg = sum(latencies) / len(latencies)
min_v = min(latencies)
max_v = max(latencies)

print("\n--- Benchmark Results ---")
print("Endpoint:", RPC_URL)
print(f"Avg: {avg:.2f} ms")
print(f"Min: {min_v:.2f} ms")
print(f"Max: {max_v:.2f} ms")
