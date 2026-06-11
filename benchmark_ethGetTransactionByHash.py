import requests
import time
import sys

if len(sys.argv) < 2:
    print("Usage: python benchmark_ethGetTransactionByHash.py <RPC_URL>")
    sys.exit(1)

RPC_URL = sys.argv[1]
TX_COUNT = 100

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


def collect_recent_tx_hashes(count):
    latest = int(rpc("eth_blockNumber", []), 16)
    hashes = []

    for block_num in range(latest, -1, -1):
        block = rpc("eth_getBlockByNumber", [hex(block_num), False])
        if block is None:
            continue
        for tx_hash in reversed(block.get("transactions", [])):
            hashes.append(tx_hash)
            if len(hashes) >= count:
                return hashes

    raise RuntimeError(f"Only found {len(hashes)} transactions across scanned blocks")


print("Collecting recent transaction hashes...")
tx_hashes = collect_recent_tx_hashes(TX_COUNT)
print(f"Collected {len(tx_hashes)} transaction hashes")

# warm-up
rpc("eth_getTransactionByHash", [tx_hashes[0]])

latencies = []
for tx_hash in tx_hashes:
    start = time.perf_counter()
    rpc("eth_getTransactionByHash", [tx_hash])
    end = time.perf_counter()
    latencies.append((end - start) * 1000)

avg = sum(latencies) / len(latencies)
min_v = min(latencies)
max_v = max(latencies)

print("\n--- Benchmark Results ---")
print("Endpoint:", RPC_URL)
print("Method: eth_getTransactionByHash")
print(f"Requests: {len(latencies)}")
print(f"Avg: {avg:.2f} ms")
print(f"Min: {min_v:.2f} ms")
print(f"Max: {max_v:.2f} ms")
