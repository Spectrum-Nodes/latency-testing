import requests
import time
import sys

if len(sys.argv) < 2:
    print("Usage: python benchmark_getTransactionByHash.py <API_URL>")
    sys.exit(1)

API_URL = sys.argv[1]
TX_COUNT = 100
CHAIN = "ethereum"

api_session = requests.Session()


def api_call(method, params):
    r = api_session.post(
        API_URL,
        json={"jsonrpc": "2.0", "method": method, "params": params, "id": 1},
        headers={"Content-Type": "application/json"},
        timeout=10,
    )
    r.raise_for_status()
    body = r.json()
    if "error" in body:
        raise RuntimeError(body["error"])
    return body.get("result")


def fetch_block(block_num):
    result = api_call("getBlockByNumber", [{"chain": CHAIN, "block": block_num}])
    entry = result["data"]["results"][0]
    if "error" in entry:
        return None
    return entry["block"]


def block_exists(block_num):
    return fetch_block(block_num) is not None


def get_latest_block():
    lo = 1
    hi = 1
    while block_exists(hi):
        lo = hi
        hi *= 2

    while lo < hi:
        mid = (lo + hi + 1) // 2
        if block_exists(mid):
            lo = mid
        else:
            hi = mid - 1

    return lo


def collect_recent_tx_hashes(count):
    latest = get_latest_block()
    hashes = []

    for block_num in range(latest, -1, -1):
        block = fetch_block(block_num)
        if block is None:
            continue
        for tx_hash in reversed(block.get("transactions", [])):
            hashes.append(tx_hash)
            if len(hashes) >= count:
                return hashes

    raise RuntimeError(f"Only found {len(hashes)} transactions across scanned blocks")


def get_transaction_by_hash(tx_hash):
    try:
        r = api_session.post(
            API_URL,
            json={
                "jsonrpc": "2.0",
                "method": "getTransactionByHash",
                "params": [{"chain": CHAIN, "hash": tx_hash}],
                "id": 1,
            },
            headers={"Content-Type": "application/json"},
            timeout=10,
        )
        r.raise_for_status()
        body = r.json()
        if "error" in body:
            return False
        if body.get("result") is None:
            return False
        return True
    except (requests.RequestException, ValueError):
        return False


print(f"Collecting {TX_COUNT} recent transaction hashes...")
tx_hashes = collect_recent_tx_hashes(TX_COUNT)
print(f"Collected {len(tx_hashes)} transaction hashes")

# warm-up
get_transaction_by_hash(tx_hashes[0])

latencies = []
successes = 0

for tx_hash in tx_hashes:
    start = time.perf_counter()
    ok = get_transaction_by_hash(tx_hash)
    end = time.perf_counter()

    if ok:
        successes += 1
        latencies.append((end - start) * 1000)

success_rate = (successes / len(tx_hashes)) * 100

print("\n--- Benchmark Results ---")
print("Endpoint:", API_URL)
print("Method: getTransactionByHash")
print(f"Chain: {CHAIN}")
print(f"Requests: {len(tx_hashes)}")
print(f"Success rate: {success_rate:.1f}% ({successes}/{len(tx_hashes)})")
if latencies:
    avg = sum(latencies) / len(latencies)
    min_v = min(latencies)
    max_v = max(latencies)
    print(f"Avg: {avg:.2f} ms")
    print(f"Min: {min_v:.2f} ms")
    print(f"Max: {max_v:.2f} ms")
else:
    print("Avg: n/a (no successful requests)")
