import requests
import time
import sys

if len(sys.argv) < 2:
    print("Usage: python benchmark_ethGetBalance.py <RPC_URL> [ADDRESS]")
    sys.exit(1)

RPC_URL = sys.argv[1]
BLOCK_COUNT = 100
DEFAULT_ADDRESS = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
ADDRESS = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_ADDRESS

session = requests.Session()


def rpc(method, params):
    r = session.post(
        RPC_URL,
        json={"jsonrpc": "2.0", "method": method, "params": params, "id": 1},
        timeout=10,
    )
    r.raise_for_status()
    body = r.json()
    if "error" in body:
        raise RuntimeError(body["error"])
    return body["result"]


def fetch_balance(block_num):
    try:
        r = session.post(
            RPC_URL,
            json={
                "jsonrpc": "2.0",
                "method": "eth_getBalance",
                "params": [ADDRESS, hex(block_num)],
                "id": 1,
            },
            timeout=10,
        )
        r.raise_for_status()
        body = r.json()
        if "error" in body or body.get("result") is None:
            return False
        return True
    except (requests.RequestException, ValueError):
        return False


latest = int(rpc("eth_blockNumber", []), 16)
block_numbers = list(range(latest - BLOCK_COUNT + 1, latest + 1))
print(f"Benchmarking eth_getBalance for {ADDRESS}")
print(f"Block heights {block_numbers[0]} to {block_numbers[-1]}")

# warm-up
fetch_balance(block_numbers[0])

latencies = []
successes = 0

for block_num in block_numbers:
    start = time.perf_counter()
    ok = fetch_balance(block_num)
    end = time.perf_counter()

    if ok:
        successes += 1
        latencies.append((end - start) * 1000)

success_rate = (successes / len(block_numbers)) * 100

print("\n--- Benchmark Results ---")
print("Endpoint:", RPC_URL)
print("Method: eth_getBalance")
print(f"Address: {ADDRESS}")
print(f"Requests: {len(block_numbers)}")
print(f"Success rate: {success_rate:.1f}% ({successes}/{len(block_numbers)})")
if latencies:
    avg = sum(latencies) / len(latencies)
    min_v = min(latencies)
    max_v = max(latencies)
    print(f"Avg: {avg:.2f} ms")
    print(f"Min: {min_v:.2f} ms")
    print(f"Max: {max_v:.2f} ms")
else:
    print("Avg: n/a (no successful requests)")
