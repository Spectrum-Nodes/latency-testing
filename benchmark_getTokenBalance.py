import requests
import time
import sys

if len(sys.argv) < 2:
    print("Usage: python benchmark_getTokenBalance.py <API_URL> [ADDRESS] [TOKEN]")
    sys.exit(1)

API_URL = sys.argv[1]
BLOCK_COUNT = 100
CHAIN = "ethereum"
DEFAULT_ADDRESS = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
DEFAULT_TOKEN = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
ADDRESS = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_ADDRESS
TOKEN = sys.argv[3] if len(sys.argv) > 3 else DEFAULT_TOKEN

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


def get_token_balance(block_height):
    try:
        r = api_session.post(
            API_URL,
            json={
                "jsonrpc": "2.0",
                "method": "getTokenBalance",
                "params": {
                    "chain": CHAIN,
                    "address": ADDRESS,
                    "token": TOKEN,
                    "blockHeight": block_height,
                },
                "id": 1,
            },
            headers={"Content-Type": "application/json"},
            timeout=10,
        )
        r.raise_for_status()
        body = r.json()
        if "error" in body:
            return False
        data = body.get("result", {}).get("data")
        if not data or not isinstance(data, dict):
            return False
        return True
    except (requests.RequestException, ValueError):
        return False


print("Resolving latest block height...")
latest = get_latest_block()
block_heights = list(range(latest - BLOCK_COUNT + 1, latest + 1))
print(f"Benchmarking getTokenBalance for {ADDRESS}")
print(f"Block heights {block_heights[0]} to {block_heights[-1]}")

# warm-up
get_token_balance(block_heights[0])

latencies = []
successes = 0

for block_height in block_heights:
    start = time.perf_counter()
    ok = get_token_balance(block_height)
    end = time.perf_counter()

    if ok:
        successes += 1
        latencies.append((end - start) * 1000)

success_rate = (successes / len(block_heights)) * 100

print("\n--- Benchmark Results ---")
print("Endpoint:", API_URL)
print("Method: getTokenBalance")
print(f"Chain: {CHAIN}")
print(f"Address: {ADDRESS}")
print(f"Token: {TOKEN}")
print(f"Requests: {len(block_heights)}")
print(f"Success rate: {success_rate:.1f}% ({successes}/{len(block_heights)})")
if latencies:
    avg = sum(latencies) / len(latencies)
    min_v = min(latencies)
    max_v = max(latencies)
    print(f"Avg: {avg:.2f} ms")
    print(f"Min: {min_v:.2f} ms")
    print(f"Max: {max_v:.2f} ms")
else:
    print("Avg: n/a (no successful requests)")
