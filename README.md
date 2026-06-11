# Spectrum Nodes Latency Benchmarks

Python scripts for measuring RPC and Spectrum API latency. Each script runs 100 requests (unless noted) and prints success rate, average, min, and max latency in milliseconds.

Requires Python 3 and `requests`:

```bash
pip install requests
```

## API benchmarks

These scripts call the Spectrum API. Pass the full API base URL **including `/v1` at the end**:

```text
https://<host>/<path>/spectrumapi/v1
```

Example:

```bash
API_URL='https://spectrum-03.simplystaking.xyz/<token>/spectrumapi/v1'
```

### `benchmark_getBalance.py`

Native balance via the Spectrum `getBalance` method at the latest 100 block heights.

```bash
python benchmark_getBalance.py <API_URL> [ADDRESS]
```

Default address: `0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045`

```bash
python benchmark_getBalance.py "$API_URL"
python benchmark_getBalance.py "$API_URL" 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045
```

### `benchmark_getTokenBalance.py`

ERC-20 token balance via the Spectrum `getTokenBalance` method at the latest 100 block heights.

```bash
python benchmark_getTokenBalance.py <API_URL> [ADDRESS] [TOKEN]
```

Defaults:

- Address: `0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045`
- Token: `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` (USDC)

```bash
python benchmark_getTokenBalance.py "$API_URL"
python benchmark_getTokenBalance.py "$API_URL" 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48
```

### `benchmark_getTransactionByHash.py`

Transaction lookup via the Spectrum `getTransactionByHash` method for 100 recent transaction hashes (collected automatically from recent blocks via the API).

```bash
python benchmark_getTransactionByHash.py <API_URL>
```

```bash
python benchmark_getTransactionByHash.py "$API_URL"
```

## RPC benchmarks

These scripts call an Ethereum JSON-RPC endpoint directly. Pass the RPC URL as the first argument.

Example:

```bash
RPC_URL='https://your-ethereum-node.example.com'
```

### `benchmark_ethBlockNumber.py`

Calls `eth_blockNumber` 100 times.

```bash
python benchmark_ethBlockNumber.py <RPC_URL>
```

### `benchmark_ethGetBlockByNumber.py`

Calls `eth_getBlockByNumber` for the latest 100 blocks.

```bash
python benchmark_ethGetBlockByNumber.py <RPC_URL>
```

### `benchmark_ethGetTransactionByHash.py`

Collects 100 recent transaction hashes from recent blocks, then calls `eth_getTransactionByHash` for each.

```bash
python benchmark_ethGetTransactionByHash.py <RPC_URL>
```

### `benchmark_ethGetBalance.py`

Calls `eth_getBalance` for one address at the latest 100 block heights.

```bash
python benchmark_ethGetBalance.py <RPC_URL> [ADDRESS]
```

Default address: `0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045`

```bash
python benchmark_ethGetBalance.py "$RPC_URL"
python benchmark_ethGetBalance.py "$RPC_URL" 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045
```

### `benchmark_ethCallTokenBalance.py`

Calls `eth_call` with ERC-20 `balanceOf(address)` calldata (ABI selector `0x70a08231`) for one address and token at the latest 100 block heights.

```bash
python benchmark_ethCallTokenBalance.py <RPC_URL> [ADDRESS] [TOKEN]
```

Defaults:

- Address: `0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045`
- Token: `0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48` (USDC)

```bash
python benchmark_ethCallTokenBalance.py "$RPC_URL"
python benchmark_ethCallTokenBalance.py "$RPC_URL" 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045 0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48
```
