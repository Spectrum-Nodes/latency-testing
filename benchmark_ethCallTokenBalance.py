import requests
import time
import sys

if len(sys.argv) < 2:
    print("Usage: python benchmark_ethCallTokenBalance.py <RPC_URL> [ADDRESS] [TOKEN]")
    sys.exit(1)

RPC_URL = sys.argv[1]
BLOCK_COUNT = 100
DEFAULT_ADDRESS = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
DEFAULT_TOKEN = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
ADDRESS = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_ADDRESS
TOKEN = sys.argv[3] if len(sys.argv) > 3 else DEFAULT_TOKEN

# ERC-20 balanceOf(address) selector from ABI
BALANCE_OF_SELECTOR = "0x70a08231"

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


def encode_balance_of_call(address):
    return BALANCE_OF_SELECTOR + address[2:].lower().rjust(64, "0")


call_data = encode_balance_of_call(ADDRESS)


def fetch_token_balance(block_num):
    try:
        r = session.post(
            RPC_URL,
            json={
                "jsonrpc": "2.0",
                "method": "eth_call",
                "params": [
                    {
                        "to": TOKEN,
                        "data": call_data,
                    },
                    hex(block_num),
                ],
                "id": 1,
            },
            timeout=10,
        )
        r.raise_for_status()
        body = r.json()
        result = body.get("result")
        if "error" in body or not result or result == "0x":
            return False
        return True
    except (requests.RequestException, ValueError):
        return False


latest = int(rpc("eth_blockNumber", []), 16)
block_numbers = list(range(latest - BLOCK_COUNT + 1, latest + 1))
print(f"Benchmarking ERC-20 balanceOf via eth_call for {ADDRESS}")
print(f"Token: {TOKEN}")
print(f"Block heights {block_numbers[0]} to {block_numbers[-1]}")

# warm-up
fetch_token_balance(block_numbers[0])

latencies = []
successes = 0

for block_num in block_numbers:
    start = time.perf_counter()
    ok = fetch_token_balance(block_num)
    end = time.perf_counter()

    if ok:
        successes += 1
        latencies.append((end - start) * 1000)

success_rate = (successes / len(block_numbers)) * 100

print("\n--- Benchmark Results ---")
print("Endpoint:", RPC_URL)
print("Method: eth_call (balanceOf)")
print(f"Address: {ADDRESS}")
print(f"Token: {TOKEN}")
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
