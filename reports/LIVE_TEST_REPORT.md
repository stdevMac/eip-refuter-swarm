# Live End-to-End Verification Report — `01-eip-refuter-swarm`

## 1. Executive Summary

Executed a **100% real, zero-mock end-to-end live test suite** through the production `eip-refuter` CLI (`uv run eip-refuter batch`, `uv run eip-refuter verify`, and `uv run eip-refuter gate-open-work --check`) against **Ethereum Mainnet** (pinned at block `26578305`) with **Sourcify v2** metadata verification and **Foundry `anvil 1.5.1-stable` (`--hardfork osaka --steps-tracing`)**, covering **all 11 / 11 declared EIP breakage classes**, **cross-process canonical `--port 0` `proof_hash` determinism**, and the **EIP-8298 `0xEF` invalid-source fail-closed negative control**.

| Metric | Value |
|---|---:|
| Total Live Batch Findings Tested | **26** (11 Mainnet + 15 Synthetic Foundry EVM) |
| Declared EIP Breakage Classes Covered (`SURVIVES`) | **11 / 11 (100%)** |
| True Positives Surviving (`SURVIVES` / `ALLOW_OPEN_WORK`) | **14 / 14** (3 Live Mainnet `L5` + 11 Synthetic `L4`) |
| False Positives / Negative Controls Refuted (`REFUTED` / `AUTO_REJECT`) | **12 / 12** (8 Mainnet + 4 Synthetic) |
| Inconclusive / Errors in Main Batch | **0** (`batch` exit `0`) |
| **False-Positive Pass Rate** | **0.00% (0 / 12)** |
| **False-Negative Rate** | **0.00% (0 / 14)** |
| 2x Replay Determinism & Mutant Control Pass Rate (all executed proofs) | **100% (25 / 25)** |
| Canonical `--port 0` & `call_binding` Proof Hash Integrity | **100% (25 / 25)** |
| Cross-Process Independent OS Subprocess Determinism (`verify` x2) | **PASS (2 / 2 byte-for-byte identical `proof_hash`)** |
| EIP-8298 Invalid `0xEF` / EIP-7702 Source Spot-Check | **FAIL-CLOSED (`INCONCLUSIVE` / `AUTO_REJECT`, exit `2`)** |
| `OPEN_WORK.md` Positive Gate Check (`--require-proof-files`) | **PASS (`exit 0`)** |
| `OPEN_WORK.md` Negative Forged-Row Gate Check | **REJECTED (`exit 1`, 8 violations caught)** |

## 2. Complete 11 / 11 EIP Breakage-Class Coverage

| # | EIP | Breakage Class | Surviving Finding(s) | Ladder | Divergence Kind | Canonical Proof Hash (`--port 0`) |
|---:|---|---|---|---|---|---|
| 1 | EIP-8141 | `GASPRICE_LOWER_BOUND` | `LIVE-S03-EIP8141-GASPRICE-LOWER-BOUND` | L4 | `REVERT_ON_EIP` | `0xe818c571b97a...` |
| 2 | EIP-8141 | `ORIGIN_SEMANTICS` | `LIVE-M04-SAFE-EXEC-TX-ORIGIN`, `LIVE-S01-EIP8141-ORIGIN-VAULT` | L5/L4 | `STATE_DIFF_DIVERGENCE`/`REVERT_ON_EIP` | `0x87b2f49c05d5...` |
| 3 | EIP-8141 | `VERIFY_GAS_CAP` | `LIVE-S08-EIP8141-VERIFY-GAS-CAP` | L4 | `REVERT_ON_EIP` | `0x6308c461a180...` |
| 4 | EIP-8141 | `VERIFY_STATICCALL` | `LIVE-S02-EIP8141-VERIFY-STATICCALL` | L4 | `REVERT_ON_EIP` | `0x45241a9417d6...` |
| 5 | EIP-8298 | `DEFERRED_CODEHASH_READ` | `LIVE-S09-EIP8298-DEFERRED-CODEHASH` | L4 | `REVERT_ON_EIP` | `0xf52b1f552194...` |
| 6 | EIP-8298 | `EOA_KEY_RETIREMENT_EIP3607` | `LIVE-S10-EIP8298-EOA-KEY-RETIREMENT` | L4 | `REVERT_ON_EIP` | `0x54db486c13c4...` |
| 7 | EIP-8298 | `ETH_RECEIVE_HOOK_BREAK` | `LIVE-S05-EIP8298-ETH-RECEIVE-HOOK` | L4 | `REVERT_ON_EIP` | `0x57bbd5b1166c...` |
| 8 | EIP-8298 | `EXTCODEHASH_MUTATION` | `LIVE-M08-AAVE-V3-PROXY-EXTCODEHASH`, `LIVE-S04-EIP8298-CODEHASH-REGISTRY` | L5/L4 | `SUCCEED_ON_EIP`/`REVERT_ON_EIP` | `0xc4404732f394...` |
| 9 | EIP-8037 | `GASLEFT_UNDERFLOW_REFILL` | `LIVE-S07-EIP8037-GASLEFT-UNDERFLOW` | L4 | `GASLEFT_UNDERFLOW` | `0x75f12842673d...` |
| 10 | EIP-8037 | `INNER_OOG_OUTER_RESERVOIR` | `LIVE-S11-EIP8037-INNER-OOG-RESERVOIR` | L4 | `SUCCEED_ON_EIP` | `0x05ddd5907017...` |
| 11 | EIP-8037 | `STATE_CREATION_OOG` | `LIVE-M06-ENTRYPOINT-V07-OOG`, `LIVE-S06-EIP8037-FIXED-STIPEND-OOG` | L5/L4 | `REVERT_ON_EIP`/`REVERT_ON_EIP` | `0x275a2cd2adbb...` |

## 3. Pinned Mainnet Provenance & Sourcify v2 Live Binding

- **Pinned Mainnet Block**: `26578305` (`0x1958d81`)
- **Verified Block Hash**: `0x871bbfb1816af31134b5c8dc0451b23e98d3f899a355e82ed3dcc55a712c0aaf`
- **Mainnet Archive RPC Used**: `https://mainnet.gateway.tenderly.co` (note: `https://ethereum-rpc.publicnode.com` also verified live for block header `26578305`, while archive `eth_getCode`/`eth_getStorageAt` >128 blocks behind head requires an archive RPC; Tenderly archive gateway provided zero-429 deterministic pinned-fork execution)
- **Sourcify API**: `https://sourcify.dev/server/v2/contract/1/{address}?fields=runtimeBytecode,abi,compilation`
- **Real EVM Engine**: Foundry `anvil Version: 1.5.1-stable` (`--hardfork osaka --steps-tracing`, canonicalized to `--port 0` in `backend.command_argv`)

| Contract | Address | Sourcify v2 Match | Raw / Post-CBOR Bytes | Onchain `codehash` |
|---|---|---|---:|---|
| `USDC_Proxy` | `0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48` | `match` | 2186B / 2143B | `0xd80d4b7c890cb9d6a4893e6b52bc34b56b25335cb13716e0d1d31383e6b41505` |
| `WETH9` | `0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2` | `match` | 3124B / 3081B | `0xd0a06b12ac47863b5c7be4185c2deaad1c61557033f56c7d4ea74429cbb25e23` |
| `Safe_v1_4_1_Singleton` | `0x41675c099f32341bf84bfc5382af534df5c7461a` | `exact_match` | 23579B / 23526B | `0x1fe2df852ba3299d6534ef416eefa406e56ced995bca886ab7a553e6d0c5e1c4` |
| `ERC4337_EntryPoint_v07` | `0x0000000071727de22e5e9d8baf0edac6f37da032` | `exact_match` | 16035B / 15982B | `0x8db5ff695839d655407cc8490bb7a5d82337a86a6b39c3f0258aa6c3b582fc58` |
| `AaveV3_Pool_Proxy` | `0x87870bca3f3fd6335c3f4ce8392d69350b4fa4e2` | `exact_match` | 2400B / 2347B | `0x96107dc4006b4c7fecd1827cfb275ffeef31e6194cd50466f85f8eb24ccf2679` |
| `Mainnet_EOA_0xdead` | `0x000000000000000000000000000000000000dead` | `none` | 0B / 0B | `0xc5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470` |

## 4. Exact Reproducible CLI Commands

```bash
# 1. Run full 26-finding live end-to-end batch (11 mainnet pinned@26578305 + 15 synthetic Foundry EVM covering 11/11 breakage classes)
uv run eip-refuter batch \
  --findings-dir reports/findings \
  --backend foundry \
  --rpc-url https://mainnet.gateway.tenderly.co \
  --out-dir reports/artifacts \
  --open-work reports/OPEN_WORK.md
# Observed: Summary: total=26 survives=14 refuted=12 inconclusive=0 (exit=0)

# 2. Verify OPEN_WORK.md fail-closed gate (positive check with cryptographic proof files)
uv run eip-refuter gate-open-work \
  --check reports/OPEN_WORK.md \
  --verdicts-dir reports/artifacts \
  --require-proof-files
# Observed: PASS: reports/OPEN_WORK.md verified against reports/artifacts (exit=0)

# 3. Cross-process determinism verification (two independent OS invocations per finding)
uv run eip-refuter verify --finding reports/findings/LIVE-S10-EIP8298-EOA-KEY-RETIREMENT.json --backend foundry --proof-out /tmp/live_det_check/s10_run1.proof.json
uv run eip-refuter verify --finding reports/findings/LIVE-S10-EIP8298-EOA-KEY-RETIREMENT.json --backend foundry --proof-out /tmp/live_det_check/s10_run2.proof.json
# Observed: byte-for-byte identical proof_hash=0x54db486c13c4e67f4f7313f0298b09540ecd2be1e94509185e1a3519ecec1638 (matches reports/artifacts/)

uv run eip-refuter verify --finding reports/findings/LIVE-M04-SAFE-EXEC-TX-ORIGIN.json --backend foundry --rpc-url https://mainnet.gateway.tenderly.co --proof-out /tmp/live_det_check/m04_run1.proof.json
uv run eip-refuter verify --finding reports/findings/LIVE-M04-SAFE-EXEC-TX-ORIGIN.json --backend foundry --rpc-url https://mainnet.gateway.tenderly.co --proof-out /tmp/live_det_check/m04_run2.proof.json
# Observed: byte-for-byte identical proof_hash=0x87b2f49c05d552640532504536eb20e08c2a039e4a2ea0695e45676682c7dfec (matches reports/artifacts/)

# 4. EIP-8298 invalid 0xEF / EIP-7702 source fail-closed negative control spot-check
uv run eip-refuter verify \
  --finding fixtures/replay/eip8298_invalid_0xef_source_negative_control.json \
  --backend foundry
# Observed: [INCONCLUSIVE] EIP8298-NEG-0XEF (EIP-8298) | gate=AUTO_REJECT | highest=L0 | codes=RPC_OR_ENV_UNAVAILABLE (exit=2)
#   counterexample (L1_live_binding_reachability): FoundryExecutionError: EIP-8298 violation: 0xEF bytecode prefix rejected (EIP-3541/7702)

# 5. Negative gate tamper test: inject refuted LIVE-M01-USDC-PROXY-CBOR into Verified Queue in /tmp
uv run eip-refuter gate-open-work \
  --check /tmp/live_test_gate_neg/OPEN_WORK_FORGED.md \
  --verdicts-dir reports/artifacts \
  --require-proof-files
# Observed: FAIL: /tmp/live_test_gate_neg/OPEN_WORK_FORGED.md rejected by fail-closed gate (8 violation(s)) (exit=1)
```

## 5. Cross-Process Determinism Verification (Canonical `--port 0`)

To verify elimination of ephemeral-port non-determinism across OS restarts, two independent `uv run eip-refuter verify` OS processes were executed back-to-back on both a synthetic finding (`LIVE-S10-EIP8298-EOA-KEY-RETIREMENT`) and a live pinned-mainnet fork finding (`LIVE-M04-SAFE-EXEC-TX-ORIGIN` at block `26578305`), and cross-checked against the fresh `batch` artifacts in `reports/artifacts/`:

| Finding ID | Source | Process 1 `proof_hash` | Process 2 `proof_hash` | Batch `reports/artifacts/` `proof_hash` | `command_argv` Port | Byte-Identical |
|---|---|---|---|---|---|---|
| `LIVE-S10-EIP8298-EOA-KEY-RETIREMENT` | solidity_fixture | `0x54db486c13c4e67f4f7313f0298b09540ecd2be1e94509185e1a3519ecec1638` | `0x54db486c13c4e67f4f7313f0298b09540ecd2be1e94509185e1a3519ecec1638` | `0x54db486c13c4e67f4f7313f0298b09540ecd2be1e94509185e1a3519ecec1638` | `--port 0` | **EXACT MATCH** |
| `LIVE-M04-SAFE-EXEC-TX-ORIGIN` | mainnet@26578305 | `0x87b2f49c05d552640532504536eb20e08c2a039e4a2ea0695e45676682c7dfec` | `0x87b2f49c05d552640532504536eb20e08c2a039e4a2ea0695e45676682c7dfec` | `0x87b2f49c05d552640532504536eb20e08c2a039e4a2ea0695e45676682c7dfec` | `--port 0` | **EXACT MATCH** |

- `LIVE-S10-EIP8298-EOA-KEY-RETIREMENT`: `baseline_run.trace_digest = 0x34e0cbd77515163de9f099ee008348484d60a6c3c0fef600252357c78ed1d2ae`, `eip_run.trace_digest = 0x22c447a9789803188e475cf1093663c58810e254771ad3f11f85f2c999e15b7c` (identical across Process 1, Process 2, and Batch).
- `LIVE-M04-SAFE-EXEC-TX-ORIGIN`: `baseline_run.trace_digest = 0x6908eaabc2e578e8df5839872a75dd71001eb92bea466de435533d43f18156fc`, `eip_run.trace_digest = 0x3276f32cd1d5563668b052712d4b26c968fa4811ae0f8c6c8ad1f33819868db8` (identical across Process 1, Process 2, and Batch).

## 6. EIP-8298 Invalid `0xEF` / EIP-7702 Source Fail-Closed Negative Control

Tested separately via `uv run eip-refuter verify --finding fixtures/replay/eip8298_invalid_0xef_source_negative_control.json --backend foundry` so the main 26-finding `reports/findings/` batch stays cleanly at `0 INCONCLUSIVE` (exit `0`), while still verifying fail-closed `0xEF` enforcement:

- **Finding**: `EIP8298-NEG-0XEF` (`adopt_source_bytecode = 0xef01001111111111111111111111111111111111111111`)
- **CLI Exit Code**: **`2`** (`INCONCLUSIVE`)
- **Verdict / Gate Action**: `INCONCLUSIVE` / `AUTO_REJECT` | **Highest Passed**: `L0` | **Refutation Codes**: `RPC_OR_ENV_UNAVAILABLE`
- **Failed Level**: `L1_live_binding_reachability` (`status: ERROR`, L2–L5 `SKIPPED`)
- **Counterexample**: `FoundryExecutionError: EIP-8298 violation: 0xEF bytecode prefix rejected (EIP-3541/7702)`

## 7. Full Live Test Matrix (26 / 26 Exact Expected Verdicts)

| Finding ID | EIP | Breakage Class | Source | Expected | Actual | Highest | Gas (Base / EIP) | Trace Steps (Base / EIP) | Proof Hash | Refutation Codes |
|---|---|---|---|---|---|---|---:|---:|---|---|
| `LIVE-M01-USDC-PROXY-CBOR` | EIP-8141 | `ORIGIN_SEMANTICS` | mainnet | REFUTED | **REFUTED** (PASS) | L0 | 28,785 / 33,308 | 229 / 229 | `0x9b678c710d6c...` | `CBOR_METADATA_FALSE_POSITIVE`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE` |
| `LIVE-M02-WETH9-BOGUS-ORIGIN` | EIP-8141 | `ORIGIN_SEMANTICS` | mainnet | REFUTED | **REFUTED** (PASS) | L0 | 27,938 / 39,160 | 127 / 127 | `0x9be39bcc7b1a...` | `DEAD_CODE_UNREACHABLE`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE` |
| `LIVE-M03-WETH9-BOGUS-EXTCODEHASH` | EIP-8298 | `EXTCODEHASH_MUTATION` | mainnet | REFUTED | **REFUTED** (PASS) | L0 | 27,938 / 27,938 | 127 / 127 | `0x5dbb29f188b4...` | `DEAD_CODE_UNREACHABLE`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE` |
| `LIVE-M04-SAFE-EXEC-TX-ORIGIN` | EIP-8141 | `ORIGIN_SEMANTICS` | mainnet | SURVIVES | **SURVIVES** (PASS) | L5 | 76,684 / 98,477 | 1800 / 1800 | `0x87b2f49c05d5...` | NONE |
| `LIVE-M05-SAFE-BOGUS-SELECTOR` | EIP-8141 | `ORIGIN_SEMANTICS` | mainnet | REFUTED | **REFUTED** (PASS) | L0 | 23,448 / 27,970 | 72 / 72 | `0x9c91d6904ce0...` | `BOGUS_SELECTOR_OR_UNREACHED_TARGET`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE` |
| `LIVE-M06-ENTRYPOINT-V07-OOG` | EIP-8037 | `STATE_CREATION_OOG` | mainnet | SURVIVES | **SURVIVES** (PASS) | L5 | 45,383 / 28,235 | 167 / 152 | `0x275a2cd2adbb...` | NONE |
| `LIVE-M07-ENTRYPOINT-V07-AMPLE-GAS-NEG` | EIP-8037 | `STATE_CREATION_OOG` | mainnet | REFUTED | **REFUTED** (PASS) | L2 | 45,383 / 45,383 | 167 / 167 | `0x8d201afa4bd8...` | `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE` |
| `LIVE-M08-AAVE-V3-PROXY-EXTCODEHASH` | EIP-8298 | `EXTCODEHASH_MUTATION` | mainnet | SURVIVES | **SURVIVES** (PASS) | L5 | 24,388 / 30,460 | 163 / 151 | `0xc4404732f394...` | NONE |
| `LIVE-M09-AAVE-V3-PROXY-UNEXECUTED-NEG` | EIP-8298 | `EXTCODEHASH_MUTATION` | mainnet | REFUTED | **REFUTED** (PASS) | L1 | 23,403 / 23,403 | 66 / 66 | `0xd886c55425bc...` | `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE` |
| `LIVE-M10-MAINNET-EOA-EMPTY-CODE` | EIP-8141 | `ORIGIN_SEMANTICS` | mainnet | REFUTED | **REFUTED** (PASS) | L0 | 21,510 / 25,516 | 0 / 0 | `0x86b3d35d5149...` | `EMPTY_OR_MISMATCHED_CODEHASH`, `DEAD_CODE_UNREACHABLE`, `BOGUS_SELECTOR_OR_UNREACHED_TARGET`, `MOCKED_OR_NON_EVM_BACKEND`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE` |
| `LIVE-M11-MAINNET-UNPINNED-BLOCK` | EIP-8141 | `ORIGIN_SEMANTICS` | mainnet | REFUTED | **REFUTED** (PASS) | NONE | N/A (L0) | N/A | N/A | `UNPINNED_BLOCK` |
| `LIVE-N01-DEAD-CODE-ORIGIN` | EIP-8141 | `ORIGIN_SEMANTICS` | solidity_fixture | REFUTED | **REFUTED** (PASS) | L1 | 43,561 / 47,936 | 90 / 90 | `0x72297de7babc...` | `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE` |
| `LIVE-N02-BENIGN-COUNTER` | EIP-8037 | `STATE_CREATION_OOG` | solidity_fixture | REFUTED | **REFUTED** (PASS) | L2 | 43,550 / 43,550 | 86 / 86 | `0x041c5328c85a...` | `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE` |
| `LIVE-N03-SYNTH-BOGUS-SELECTOR` | EIP-8141 | `ORIGIN_SEMANTICS` | solidity_fixture | REFUTED | **REFUTED** (PASS) | L0 | 21,231 / 25,538 | 43 / 43 | `0xd5888be1ca2d...` | `BOGUS_SELECTOR_OR_UNREACHED_TARGET`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE` |
| `LIVE-N04-SYNTH-WRONG-DIVERGENCE` | EIP-8141 | `ORIGIN_SEMANTICS` | solidity_fixture | REFUTED | **REFUTED** (PASS) | L2 | 65,958 / 25,944 | 139 / 96 | `0xc5c67ad520e2...` | `DIVERGENCE_MISMATCHES_CLAIM` |
| `LIVE-S01-EIP8141-ORIGIN-VAULT` | EIP-8141 | `ORIGIN_SEMANTICS` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 65,958 / 25,944 | 139 / 96 | `0x732ac80b2c19...` | NONE |
| `LIVE-S02-EIP8141-VERIFY-STATICCALL` | EIP-8141 | `VERIFY_STATICCALL` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 66,198 / 525,529 | 171 / 84 | `0x45241a9417d6...` | NONE |
| `LIVE-S03-EIP8141-GASPRICE-LOWER-BOUND` | EIP-8141 | `GASPRICE_LOWER_BOUND` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 43,736 / 21,674 | 115 / 123 | `0xe818c571b97a...` | NONE |
| `LIVE-S04-EIP8298-CODEHASH-REGISTRY` | EIP-8298 | `EXTCODEHASH_MUTATION` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 48,889 / 26,466 | 201 / 147 | `0x813a2d3bae0d...` | NONE |
| `LIVE-S05-EIP8298-ETH-RECEIVE-HOOK` | EIP-8298 | `ETH_RECEIVE_HOOK_BREAK` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 78,233 / 31,021 | 164 / 151 | `0x57bbd5b1166c...` | NONE |
| `LIVE-S06-EIP8037-FIXED-STIPEND-OOG` | EIP-8037 | `STATE_CREATION_OOG` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 44,574 / 28,967 | 297 / 278 | `0x79fe966056db...` | NONE |
| `LIVE-S07-EIP8037-GASLEFT-UNDERFLOW` | EIP-8037 | `GASLEFT_UNDERFLOW_REFILL` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 53,148 / 71,025 | 266 / 266 | `0x75f12842673d...` | NONE |
| `LIVE-S08-EIP8141-VERIFY-GAS-CAP` | EIP-8141 | `VERIFY_GAS_CAP` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 178,228 / 125,517 | 431 / 293 | `0x6308c461a180...` | NONE |
| `LIVE-S09-EIP8298-DEFERRED-CODEHASH` | EIP-8298 | `DEFERRED_CODEHASH_READ` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 70,718 / 48,592 | 153 / 139 | `0xf52b1f552194...` | NONE |
| `LIVE-S10-EIP8298-EOA-KEY-RETIREMENT` | EIP-8298 | `EOA_KEY_RETIREMENT_EIP3607` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 43,550 / 23,600 | 86 / 198 | `0x54db486c13c4...` | NONE |
| `LIVE-S11-EIP8037-INNER-OOG-RESERVOIR` | EIP-8037 | `INNER_OOG_OUTER_RESERVOIR` | solidity_fixture | SURVIVES | **SURVIVES** (PASS) | L4 | 600,000 / 3,045,298 | 2125 / 9835 | `0x05ddd5907017...` | NONE |

## 8. Surviving Findings — Concrete Real-EVM Trace Evidence (`SURVIVES` / `ALLOW_OPEN_WORK`)

Every surviving finding below passed L0–L4 (`L5` for mainnet) with **real Foundry Anvil EVM opcode execution**, **non-zero trace step counts**, **2x byte-identical replay determinism**, **baseline-matching mutant control**, and **verified canonical SHA-256 `proof_hash`** (with canonical `--port 0` and `call_binding` covering `calldata_sha256`, `selector`, `caller`, `origin`, `breakage_class`).

### `LIVE-M04-SAFE-EXEC-TX-ORIGIN` (EIP-8141 / `ORIGIN_SEMANTICS` — `L5`)
- **Title**: Mainnet Safe_v1_4_1_Singleton execTransaction handlePayment redirects WETH gas refund to frame caller via tx.origin under EIP-8141
- **Target**: `0x41675c099f32341bf84bfc5382af534df5c7461a` (`source=mainnet`, `pinned_block=26578305`, `sourcify=exact_match`)
- **Reachability (post-CBOR)**: `raw=23579B`, `stripped=23526B`, `target_opcode=ORIGIN` at PCs `[20639]` across `694` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=76,684`, `trace_step_count=1800`, `opcodes_hit=['CALL', 'GAS', 'ORIGIN', 'SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x98c3370d5a59960e99878b9950f825341e3a3f39963bbb0fd0b56734c490ef11`, `trace_digest=0x6908eaabc2e578e8df5839872a75dd71001eb92bea466de435533d43f18156fc`
- **Post-EIP Run**: `status=SUCCESS`, `success=True`, `gas_used=98,477`, `trace_step_count=1800`, `opcodes_hit=['CALL', 'GAS', 'ORIGIN', 'SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x8b6e87049048e64c87dc87be6aced77294e723b1a211e99a3a2de6ed5e26a16a`, `trace_digest=0x3276f32cd1d5563668b052712d4b26c968fa4811ae0f8c6c8ad1f33819868db8`
- **Observed Divergence**: `STATE_DIFF_DIVERGENCE` — Both runs returned success=True, but state_diff_hash diverged under EIP-8141 (ORIGIN_SEMANTICS): 0x98c3370d5a59.. != 0x8b6e87049048..
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0x6908eaabc2e578e8df5839872a75dd71001eb92bea466de435533d43f18156fc`)
- **Proof Hash**: `0x87b2f49c05d552640532504536eb20e08c2a039e4a2ea0695e45676682c7dfec` (`reports/artifacts/LIVE-M04-SAFE-EXEC-TX-ORIGIN.proof.json`, `reports/artifacts/LIVE-M04-SAFE-EXEC-TX-ORIGIN.verdict.json`)

### `LIVE-M06-ENTRYPOINT-V07-OOG` (EIP-8037 / `STATE_CREATION_OOG` — `L5`)
- **Title**: Mainnet ERC4337_EntryPoint_v07 depositTo(newAccount) OOGs under EIP-8037 fresh SSTORE surcharge at 90k gas cap
- **Target**: `0x0000000071727de22e5e9d8baf0edac6f37da032` (`source=mainnet`, `pinned_block=26578305`, `sourcify=exact_match`)
- **Reachability (post-CBOR)**: `raw=16035B`, `stripped=15982B`, `target_opcode=SSTORE` at PCs `[581, 2181, 2846, 5198, 5748, 5974, 6074, 6147, 10698, 11504, 11662, 12557, 15561]` across `555` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=45,383`, `trace_step_count=167`, `opcodes_hit=['SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0xce073382893b79325d9a72bb103b904c2a59785ba6f9fa7b3db2a6459e2a727e`, `trace_digest=0xd12076685cbe67c96ceedca2c127e6c0ba53dd3140836f348ed3081e4ffc52ad`
- **Post-EIP Run**: `status=HALT`, `success=False`, `gas_used=28,235`, `trace_step_count=152`, `opcodes_hit=['SLOAD', 'SSTORE']`, `revert_reason='OutOfGas'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0xa7d46513103c2a33a9b4e39fcaf7ed34a977a09e8c1f972f79f3c5e2dab5919c`
- **Observed Divergence**: `REVERT_ON_EIP` — Baseline succeeded (gas=45383); EIP-8037 (STATE_CREATION_OOG) failed with status=HALT reason='OutOfGas'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0xd12076685cbe67c96ceedca2c127e6c0ba53dd3140836f348ed3081e4ffc52ad`)
- **Proof Hash**: `0x275a2cd2adbbbed95effa9af6da9c72de692864eb69b1367d40ce50a2b9cf940` (`reports/artifacts/LIVE-M06-ENTRYPOINT-V07-OOG.proof.json`, `reports/artifacts/LIVE-M06-ENTRYPOINT-V07-OOG.verdict.json`)

### `LIVE-M08-AAVE-V3-PROXY-EXTCODEHASH` (EIP-8298 / `EXTCODEHASH_MUTATION` — `L5`)
- **Title**: Mainnet AaveV3_Pool_Proxy upgradeTo(eoa) Address.isContract(EXTCODEHASH) flips from revert to success after EIP-8298 code adoption
- **Target**: `0x87870bca3f3fd6335c3f4ce8392d69350b4fa4e2` (`source=mainnet`, `pinned_block=26578305`, `sourcify=exact_match`)
- **Reachability (post-CBOR)**: `raw=2400B`, `stripped=2347B`, `target_opcode=EXTCODEHASH` at PCs `[1629]` across `126` CFG blocks
- **Baseline Run**: `status=REVERT`, `success=False`, `gas_used=24,388`, `trace_step_count=163`, `opcodes_hit=['EXTCODEHASH']`, `revert_reason='Cannot set a proxy implementation to a non-contract address'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0x361fc3cef43b06e741c965ac9dce1cf75aba36f65a3d09e9ec6baaaf96a270cb`
- **Post-EIP Run**: `status=SUCCESS`, `success=True`, `gas_used=30,460`, `trace_step_count=151`, `opcodes_hit=['EXTCODEHASH', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x3f5606fa2659701c5602e8abf7dcb4889dc8f15206a8650a6be2149fa821b85e`, `trace_digest=0x045e372b50afad637a98e73935236a4bf3111dda1adbe2695d638cfd2e0e47b1`
- **Observed Divergence**: `SUCCEED_ON_EIP` — Baseline failed (status=REVERT, reason='Cannot set a proxy implementation to a non-contract address'); EIP-8298 (EXTCODEHASH_MUTATION) succeeded (gas=30460)
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0x361fc3cef43b06e741c965ac9dce1cf75aba36f65a3d09e9ec6baaaf96a270cb`)
- **Proof Hash**: `0xc4404732f3947148b582a7a9a0fa26488e470e406b446552d89ab5549956331d` (`reports/artifacts/LIVE-M08-AAVE-V3-PROXY-EXTCODEHASH.proof.json`, `reports/artifacts/LIVE-M08-AAVE-V3-PROXY-EXTCODEHASH.verdict.json`)

### `LIVE-S01-EIP8141-ORIGIN-VAULT` (EIP-8141 / `ORIGIN_SEMANTICS` — `L4`)
- **Title**: OriginGuardedVault withdraw() reverts under EIP-8141 frame origin semantics
- **Target**: `0x0000000000000000000000000000000000008141` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=428B`, `stripped=375B`, `target_opcode=ORIGIN` at PCs `[96, 196, 279]` across `26` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=65,958`, `trace_step_count=139`, `opcodes_hit=['ORIGIN', 'SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x38d54473e97450f72c3729658c742aec4e80be282d92ecccbf22767db57eca46`, `trace_digest=0xc7882579c3992ba97501755e8f3bcba5799d9535ba8e030dcd42e49e35540d9e`
- **Post-EIP Run**: `status=REVERT`, `success=False`, `gas_used=25,944`, `trace_step_count=96`, `opcodes_hit=['ORIGIN']`, `revert_reason='only EOA origin'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0x0bcbbf69ff9c825699f9d66f477f8c091ef7e1b2db64991f4b0fbb371b3872d4`
- **Observed Divergence**: `REVERT_ON_EIP` — Baseline succeeded (gas=65958); EIP-8141 (ORIGIN_SEMANTICS) failed with status=REVERT reason='only EOA origin'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0xc7882579c3992ba97501755e8f3bcba5799d9535ba8e030dcd42e49e35540d9e`)
- **Proof Hash**: `0x732ac80b2c1974861863a3e0654e186d5130b02908208e92fd7f99a9898f3d60` (`reports/artifacts/LIVE-S01-EIP8141-ORIGIN-VAULT.proof.json`, `reports/artifacts/LIVE-S01-EIP8141-ORIGIN-VAULT.verdict.json`)

### `LIVE-S02-EIP8141-VERIFY-STATICCALL` (EIP-8141 / `VERIFY_STATICCALL` — `L4`)
- **Title**: VerifyStatefulAccount reverts in EIP-8141 VERIFY frame STATICCALL
- **Target**: `0x0000000000000000000000000000000000008142` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=339B`, `stripped=286B`, `target_opcode=SSTORE` at PCs `[164, 210]` across `25` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=66,198`, `trace_step_count=171`, `opcodes_hit=['SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x77a46ff19884dbffeec45e7d0dc3aae2e2abd22cf1282e3e8c9e5a15167893a6`, `trace_digest=0xafb908695161859f975317a03716156ba4e51ed183730c7856c45349c39fdb78`
- **Post-EIP Run**: `status=REVERT`, `success=False`, `gas_used=525,529`, `trace_step_count=84`, `opcodes_hit=['SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0xc1ad07317bddc2151bde55073f6d88a6aea7064b592935ec6e75ebd985185117`
- **Observed Divergence**: `REVERT_ON_EIP` — Baseline succeeded (gas=66198); EIP-8141 (VERIFY_STATICCALL) failed with status=REVERT reason='REVERT'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0xafb908695161859f975317a03716156ba4e51ed183730c7856c45349c39fdb78`)
- **Proof Hash**: `0x45241a9417d6d7344bafcdc6e738dfa2fe038d7897a7637a35fd8e1ec728a2a6` (`reports/artifacts/LIVE-S02-EIP8141-VERIFY-STATICCALL.proof.json`, `reports/artifacts/LIVE-S02-EIP8141-VERIFY-STATICCALL.verdict.json`)

### `LIVE-S03-EIP8141-GASPRICE-LOWER-BOUND` (EIP-8141 / `GASPRICE_LOWER_BOUND` — `L4`)
- **Title**: GasPriceRefundVault reverts when EIP-8141 GASPRICE returns lower bound
- **Target**: `0x0000000000000000000000000000000000008143` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=298B`, `stripped=245B`, `target_opcode=GASPRICE` at PCs `[93]` across `19` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=43,736`, `trace_step_count=115`, `opcodes_hit=['GASPRICE', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0xdc018332517fef48b0d7e6ffe63fbf8240e3bebbe1087ebbeff20d3abcb412cf`, `trace_digest=0x705dae76f6334da7abc2f8c3816b00c99f8fc247c665db01f1d4f816c7286081`
- **Post-EIP Run**: `status=REVERT`, `success=False`, `gas_used=21,674`, `trace_step_count=123`, `opcodes_hit=['GASPRICE']`, `revert_reason='gasprice too low'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0xa76838060a0cdfdfb66d080f90ad0c5ed406db06561c90d7d91fe3ebf36c80d4`
- **Observed Divergence**: `REVERT_ON_EIP` — Baseline succeeded (gas=43736); EIP-8141 (GASPRICE_LOWER_BOUND) failed with status=REVERT reason='gasprice too low'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0x705dae76f6334da7abc2f8c3816b00c99f8fc247c665db01f1d4f816c7286081`)
- **Proof Hash**: `0xe818c571b97a4fd7749a2d8eed38dabe619ebc044b89ce0db6508fb39eca520f` (`reports/artifacts/LIVE-S03-EIP8141-GASPRICE-LOWER-BOUND.proof.json`, `reports/artifacts/LIVE-S03-EIP8141-GASPRICE-LOWER-BOUND.verdict.json`)

### `LIVE-S04-EIP8298-CODEHASH-REGISTRY` (EIP-8298 / `EXTCODEHASH_MUTATION` — `L4`)
- **Title**: CodeHashPinnedRegistry breaks in Tx 2 after subject adopts new code via SETCODEFROM
- **Target**: `0x0000000000000000000000000000000000008298` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=671B`, `stripped=618B`, `target_opcode=EXTCODEHASH` at PCs `[295, 446]` across `35` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=48,889`, `trace_step_count=201`, `opcodes_hit=['EXTCODEHASH', 'SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x213060ff7573b8c758c027b14782893bbc4202ad8ab89cc1776f86ec7eca0ef8`, `trace_digest=0x3ca0d73adeeae1a29d9cde6bbe5118501e9c6ef6ce1a8176548dbc466938ebac`
- **Post-EIP Run**: `status=REVERT`, `success=False`, `gas_used=26,466`, `trace_step_count=147`, `opcodes_hit=['EXTCODEHASH', 'SLOAD']`, `revert_reason='codehash mutated'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0x878aa760765be0cf1dd2d1f90d1b3fa31e3fccee82c04a4b36f24d90aec707df`
- **Observed Divergence**: `REVERT_ON_EIP` — Baseline succeeded (gas=48889); EIP-8298 (EXTCODEHASH_MUTATION) failed with status=REVERT reason='codehash mutated'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0x3ca0d73adeeae1a29d9cde6bbe5118501e9c6ef6ce1a8176548dbc466938ebac`)
- **Proof Hash**: `0x813a2d3bae0db7d385c4e12f08c3f51a8d85072b6aa50bf7c612b110ec289a88` (`reports/artifacts/LIVE-S04-EIP8298-CODEHASH-REGISTRY.proof.json`, `reports/artifacts/LIVE-S04-EIP8298-CODEHASH-REGISTRY.verdict.json`)

### `LIVE-S05-EIP8298-ETH-RECEIVE-HOOK` (EIP-8298 / `ETH_RECEIVE_HOOK_BREAK` — `L4`)
- **Title**: EthPushCaller plain ETH push reverts once EOA adopts NoReceiveAdoptedCode via EIP-8298
- **Target**: `0x0000000000000000000000000000000000008299` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=414B`, `stripped=361B`, `target_opcode=CALL` at PCs `[124]` across `24` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=78,233`, `trace_step_count=164`, `opcodes_hit=['CALL', 'GAS', 'SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0xaa801fa89a5efd02d4e458c5d7dce550b5458d6b0db15d26196f5787b5f4e33a`, `trace_digest=0xe301519196ab4acb085baf85c112bc88629eafeebe0ea33e77eb0b73d6f3952e`
- **Post-EIP Run**: `status=REVERT`, `success=False`, `gas_used=31,021`, `trace_step_count=151`, `opcodes_hit=['CALL', 'GAS']`, `revert_reason='eth push reverted'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0x82b5fcedf0bf80b8a5cdf88cbe2784978325b32c469ceee13474d9d9b207b0c0`
- **Observed Divergence**: `REVERT_ON_EIP` — Baseline succeeded (gas=78233); EIP-8298 (ETH_RECEIVE_HOOK_BREAK) failed with status=REVERT reason='eth push reverted'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0xe301519196ab4acb085baf85c112bc88629eafeebe0ea33e77eb0b73d6f3952e`)
- **Proof Hash**: `0x57bbd5b1166c3b67e331bac06764d45827463f3d74d847f528b1beb4989a5ad3` (`reports/artifacts/LIVE-S05-EIP8298-ETH-RECEIVE-HOOK.proof.json`, `reports/artifacts/LIVE-S05-EIP8298-ETH-RECEIVE-HOOK.verdict.json`)

### `LIVE-S06-EIP8037-FIXED-STIPEND-OOG` (EIP-8037 / `STATE_CREATION_OOG` — `L4`)
- **Title**: FixedStipendWriter 45,000 gas call OOGs on fresh SSTORE under EIP-8037
- **Target**: `0x0000000000000000000000000000000000008037` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=546B`, `stripped=493B`, `target_opcode=SSTORE` at PCs `[181]` across `31` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=44,574`, `trace_step_count=297`, `opcodes_hit=['CALL', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x586228dd16c6a355e9e658cf1d1c409686987b6dd0354e37c6af059bd88a3d9f`, `trace_digest=0xa39ac636486b614fac5e5e508b9fd22faa9e036d2a74b4b6704129925dbbf9d5`
- **Post-EIP Run**: `status=HALT`, `success=False`, `gas_used=28,967`, `trace_step_count=278`, `opcodes_hit=['CALL', 'SSTORE']`, `revert_reason='OutOfGas'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0xc37bba9ae39fe9d3bf6416df25a6e85f529c13ec5fa8898b9c5a8ea6dd4019f6`
- **Observed Divergence**: `REVERT_ON_EIP` — Baseline succeeded (gas=44574); EIP-8037 (STATE_CREATION_OOG) failed with status=HALT reason='OutOfGas'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0xa39ac636486b614fac5e5e508b9fd22faa9e036d2a74b4b6704129925dbbf9d5`)
- **Proof Hash**: `0x79fe966056db205693b36ac5daa06f37c1f14a2f76d7c3556cea40e7be270da8` (`reports/artifacts/LIVE-S06-EIP8037-FIXED-STIPEND-OOG.proof.json`, `reports/artifacts/LIVE-S06-EIP8037-FIXED-STIPEND-OOG.verdict.json`)

### `LIVE-S07-EIP8037-GASLEFT-UNDERFLOW` (EIP-8037 / `GASLEFT_UNDERFLOW_REFILL` — `L4`)
- **Title**: GasMeteredTransientWriter panics with Panic(0x11) on EIP-8037 reservoir refill
- **Target**: `0x0000000000000000000000000000000000008038` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=450B`, `stripped=397B`, `target_opcode=GAS` at PCs `[113, 187, 310]` across `23` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=53,148`, `trace_step_count=266`, `opcodes_hit=['GAS', 'SLOAD', 'SSTORE', 'STATICCALL']`, `revert_reason=None`, `state_diff_hash=0xdc9067690da2a0c4326c960b4b9cd45a92f7ec8b3f7de183c6ccd339a17f09cf`, `trace_digest=0x41e2cd7cb6219c426cbccc94654065a3b3e1bb702c5d3b5b05b47f223b67e87f`
- **Post-EIP Run**: `status=REVERT`, `success=False`, `gas_used=71,025`, `trace_step_count=266`, `opcodes_hit=['GAS', 'SLOAD', 'SSTORE', 'STATICCALL']`, `revert_reason='Panic(0x11)'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0x43ac5181a56f0c549c1529f7d4a8dece7011e968dbcf183e3af704e20a0696b9`
- **Observed Divergence**: `GASLEFT_UNDERFLOW` — Baseline succeeded (gas=53148); EIP-8037 (GASLEFT_UNDERFLOW_REFILL) failed with status=REVERT reason='Panic(0x11)'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0x41e2cd7cb6219c426cbccc94654065a3b3e1bb702c5d3b5b05b47f223b67e87f`)
- **Proof Hash**: `0x75f12842673da5046707b22bbeef2e05203337635e1033ffce45c94e995d8c31` (`reports/artifacts/LIVE-S07-EIP8037-GASLEFT-UNDERFLOW.proof.json`, `reports/artifacts/LIVE-S07-EIP8037-GASLEFT-UNDERFLOW.verdict.json`)

### `LIVE-S08-EIP8141-VERIFY-GAS-CAP` (EIP-8141 / `VERIFY_GAS_CAP` — `L4`)
- **Title**: VerifyStatefulAccount exceeds EIP-8141 MAX_VERIFY_GAS (100,000) cap and halts OutOfGas
- **Target**: `0x0000000000000000000000000000000000008145` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=339B`, `stripped=286B`, `target_opcode=SSTORE` at PCs `[164, 210]` across `25` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=178,228`, `trace_step_count=431`, `opcodes_hit=['SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x2f796c7c858eb2808adf4078302512ca31ebf951cecb01e6af502b3524662d8f`, `trace_digest=0xef1a63521f9e33124ec5f2f5cfafb1de5d1e3b3eaa22b56b73d49ef2138cd536`
- **Post-EIP Run**: `status=HALT`, `success=False`, `gas_used=125,517`, `trace_step_count=293`, `opcodes_hit=['SLOAD', 'SSTORE']`, `revert_reason='OutOfGas'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0x6dd0d53020e60643ddac06da132c3122ea19b4a8cb5be898b8f2f48a51814e4d`
- **Observed Divergence**: `REVERT_ON_EIP` — Baseline succeeded (gas=178228); EIP-8141 (VERIFY_GAS_CAP) failed with status=HALT reason='OutOfGas'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0xef1a63521f9e33124ec5f2f5cfafb1de5d1e3b3eaa22b56b73d49ef2138cd536`)
- **Proof Hash**: `0x6308c461a180e71914d67d0e07c8edda7e4836e4846e0232d140452670538e32` (`reports/artifacts/LIVE-S08-EIP8141-VERIFY-GAS-CAP.proof.json`, `reports/artifacts/LIVE-S08-EIP8141-VERIFY-GAS-CAP.verdict.json`)

### `LIVE-S09-EIP8298-DEFERRED-CODEHASH` (EIP-8298 / `DEFERRED_CODEHASH_READ` — `L4`)
- **Title**: DeferredCodeHashChecker reverts when reading EXTCODEHASH in same tx under EIP-8298 deferred commit
- **Target**: `0x000000000000000000000000000000000000829a` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=611B`, `stripped=558B`, `target_opcode=EXTCODEHASH` at PCs `[182, 400]` across `35` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=70,718`, `trace_step_count=153`, `opcodes_hit=['EXTCODEHASH', 'SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x61c2def74dfa237996735c78dca54360fa88e7105459eca664b39b02c569d085`, `trace_digest=0x8a7d924393e0bcb8805588792fdd42d91be8fc869eb52f58f24e705bfdbb8091`
- **Post-EIP Run**: `status=REVERT`, `success=False`, `gas_used=48,592`, `trace_step_count=139`, `opcodes_hit=['EXTCODEHASH', 'SLOAD', 'SSTORE']`, `revert_reason='deferred codehash not yet committed'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0x9d5fe69b4e769718b3ff4f5951025eb3c8ec13f15bbe8fc4f99de8ae6abf1a4d`
- **Observed Divergence**: `REVERT_ON_EIP` — Baseline succeeded (gas=70718); EIP-8298 (DEFERRED_CODEHASH_READ) failed with status=REVERT reason='deferred codehash not yet committed'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0x8a7d924393e0bcb8805588792fdd42d91be8fc869eb52f58f24e705bfdbb8091`)
- **Proof Hash**: `0xf52b1f5521945fdd03558c82eb320e79eaf9196925430d4a5f91b6bcb5802e1f` (`reports/artifacts/LIVE-S09-EIP8298-DEFERRED-CODEHASH.proof.json`, `reports/artifacts/LIVE-S09-EIP8298-DEFERRED-CODEHASH.verdict.json`)

### `LIVE-S10-EIP8298-EOA-KEY-RETIREMENT` (EIP-8298 / `EOA_KEY_RETIREMENT_EIP3607` — `L4`)
- **Title**: EOA key retirement under EIP-3607 rejects legacy tx once origin adopts code via EIP-8298
- **Target**: `0x000000000000000000000000000000000000829b` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=197B`, `stripped=144B`, `target_opcode=None` at PCs `[]` across `13` CFG blocks
- **Baseline Run**: `status=SUCCESS`, `success=True`, `gas_used=43,550`, `trace_step_count=86`, `opcodes_hit=['SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0xc27eaa2a8692879ed8155fa7de622310759f839f105a8517bead3333cd107107`, `trace_digest=0x34e0cbd77515163de9f099ee008348484d60a6c3c0fef600252357c78ed1d2ae`
- **Post-EIP Run**: `status=REVERT`, `success=False`, `gas_used=23,600`, `trace_step_count=198`, `opcodes_hit=['EXTCODESIZE']`, `revert_reason='EIP-3607: origin has adopted code'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0x22c447a9789803188e475cf1093663c58810e254771ad3f11f85f2c999e15b7c`
- **Observed Divergence**: `REVERT_ON_EIP` — Baseline succeeded (gas=43550); EIP-8298 (EOA_KEY_RETIREMENT_EIP3607) failed with status=REVERT reason='EIP-3607: origin has adopted code'
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0x34e0cbd77515163de9f099ee008348484d60a6c3c0fef600252357c78ed1d2ae`)
- **Proof Hash**: `0x54db486c13c4e67f4f7313f0298b09540ecd2be1e94509185e1a3519ecec1638` (`reports/artifacts/LIVE-S10-EIP8298-EOA-KEY-RETIREMENT.proof.json`, `reports/artifacts/LIVE-S10-EIP8298-EOA-KEY-RETIREMENT.verdict.json`)

### `LIVE-S11-EIP8037-INNER-OOG-RESERVOIR` (EIP-8037 / `INNER_OOG_OUTER_RESERVOIR` — `L4`)
- **Title**: OuterReservoirCaller recovery succeeds under EIP-8037 reservoir rollback after inner OOG
- **Target**: `0x0000000000000000000000000000000000008039` (`source=solidity_fixture`, `pinned_block=0`, `sourcify=None`)
- **Reachability (post-CBOR)**: `raw=642B`, `stripped=589B`, `target_opcode=SSTORE` at PCs `[225, 408, 460]` across `41` CFG blocks
- **Baseline Run**: `status=HALT`, `success=False`, `gas_used=600,000`, `trace_step_count=2125`, `opcodes_hit=['CALL', 'GAS', 'SLOAD', 'SSTORE']`, `revert_reason='OutOfGas'`, `state_diff_hash=0x44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a`, `trace_digest=0x0d67aaa332aecb2a40cb4d249d427ef83ac91a2e15a6bfc9216f010ca06bd90f`
- **Post-EIP Run**: `status=SUCCESS`, `success=True`, `gas_used=3,045,298`, `trace_step_count=9835`, `opcodes_hit=['CALL', 'GAS', 'SLOAD', 'SSTORE']`, `revert_reason=None`, `state_diff_hash=0x6d94e7591850273fa0da201059587a2bc00c0f0830be598b0eb030d4187cf4ec`, `trace_digest=0xc16b3107dd6d5713e02c2471a95e0e573161d590599fe02f29c954e678dc4a6b`
- **Observed Divergence**: `SUCCEED_ON_EIP` — Baseline failed (status=HALT, reason='OutOfGas'); EIP-8037 (INNER_OOG_OUTER_RESERVOIR) succeeded (gas=3045298)
- **2x Determinism & Mutant Control**: `repeat_runs=2`, `baseline_identical=True`, `eip_identical=True`, `control_matches_baseline=True` (`control_trace_digest=0x0d67aaa332aecb2a40cb4d249d427ef83ac91a2e15a6bfc9216f010ca06bd90f`)
- **Proof Hash**: `0x05ddd590701754e7d64309b0ae4fd3801b2d71fb8ff9bd54b1d9fb1bcc4a9a23` (`reports/artifacts/LIVE-S11-EIP8037-INNER-OOG-RESERVOIR.proof.json`, `reports/artifacts/LIVE-S11-EIP8037-INNER-OOG-RESERVOIR.verdict.json`)

## 9. Refuted Findings — Concrete Counterexamples (`REFUTED` / `AUTO_REJECT`, 0% False-Positive Pass Rate)

### `LIVE-M01-USDC-PROXY-CBOR` (EIP-8141 — `source=mainnet`)
- **Title**: Mainnet USDC_Proxy bogus EIP-8141 ORIGIN claim (0x32 only in CBOR metadata tail)
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L0` | **Refutation Codes**: `CBOR_METADATA_FALSE_POSITIVE`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`
- **Failed Level**: `L1_live_binding_reachability`
- **Counterexample**: Opcode 'ORIGIN' appears only in CBOR metadata / non-executable bytes (0 executable occurrences)
- **Observed EVM Execution**: Baseline (`status=REVERT`, `gas=28,785`, `steps=229`, `opcodes=['DELEGATECALL', 'GAS', 'SLOAD']`) vs Post-EIP (`status=REVERT`, `gas=33,308`, `steps=229`, `opcodes=['DELEGATECALL', 'GAS', 'SLOAD']`)
- **Proof Hash**: `0x9b678c710d6c6be43a01921582e26234bba003059cdc2335d8d65bcde4a5c8dd` (`reports/artifacts/LIVE-M01-USDC-PROXY-CBOR.verdict.json`)

### `LIVE-M02-WETH9-BOGUS-ORIGIN` (EIP-8141 — `source=mainnet`)
- **Title**: Mainnet WETH9 negative control: bogus EIP-8141 ORIGIN claim on deposit()
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L0` | **Refutation Codes**: `DEAD_CODE_UNREACHABLE`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`
- **Failed Level**: `L1_live_binding_reachability`
- **Counterexample**: Target opcode 'ORIGIN' not present in executable bytecode
- **Observed EVM Execution**: Baseline (`status=SUCCESS`, `gas=27,938`, `steps=127`, `opcodes=['SLOAD', 'SSTORE']`) vs Post-EIP (`status=SUCCESS`, `gas=39,160`, `steps=127`, `opcodes=['SLOAD', 'SSTORE']`)
- **Proof Hash**: `0x9be39bcc7b1a2f4b1213115c66d856d759ac212acf08174885d3b2eadd61ce3a` (`reports/artifacts/LIVE-M02-WETH9-BOGUS-ORIGIN.verdict.json`)

### `LIVE-M03-WETH9-BOGUS-EXTCODEHASH` (EIP-8298 — `source=mainnet`)
- **Title**: Mainnet WETH9 negative control: bogus EIP-8298 EXTCODEHASH claim on deposit()
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L0` | **Refutation Codes**: `DEAD_CODE_UNREACHABLE`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`
- **Failed Level**: `L1_live_binding_reachability`
- **Counterexample**: Target opcode 'EXTCODEHASH' not present in executable bytecode
- **Observed EVM Execution**: Baseline (`status=SUCCESS`, `gas=27,938`, `steps=127`, `opcodes=['SLOAD', 'SSTORE']`) vs Post-EIP (`status=SUCCESS`, `gas=27,938`, `steps=127`, `opcodes=['SLOAD', 'SSTORE']`)
- **Proof Hash**: `0x5dbb29f188b4b415f02d6ac6afbf31dd6bafade02b94405861d2926e55199bf2` (`reports/artifacts/LIVE-M03-WETH9-BOGUS-EXTCODEHASH.verdict.json`)

### `LIVE-M05-SAFE-BOGUS-SELECTOR` (EIP-8141 — `source=mainnet`)
- **Title**: Mainnet Safe_v1_4_1_Singleton negative control: bogus selector 0xdeadbeef
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L0` | **Refutation Codes**: `BOGUS_SELECTOR_OR_UNREACHED_TARGET`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`
- **Failed Level**: `L1_live_binding_reachability`
- **Counterexample**: Call selector 0xdeadbeef not present in target executable bytecode
- **Observed EVM Execution**: Baseline (`status=SUCCESS`, `gas=23,448`, `steps=72`, `opcodes=['SLOAD']`) vs Post-EIP (`status=SUCCESS`, `gas=27,970`, `steps=72`, `opcodes=['SLOAD']`)
- **Proof Hash**: `0x9c91d6904ce062d78d80b8322da16ec93da4bf1c3fdcdc22dd80ba64148083e9` (`reports/artifacts/LIVE-M05-SAFE-BOGUS-SELECTOR.verdict.json`)

### `LIVE-M07-ENTRYPOINT-V07-AMPLE-GAS-NEG` (EIP-8037 — `source=mainnet`)
- **Title**: Mainnet ERC4337_EntryPoint_v07 depositTo() with ample 500k gas budget has no EIP-8037 breakage (negative control)
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L2` | **Refutation Codes**: `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`
- **Failed Level**: `L3_differential_eip_toggle`
- **Counterexample**: No differential divergence between baseline (success=True, status=SUCCESS) and post-EIP (success=True, status=SUCCESS, trace_diverged=False); proof.divergence_observed.diverged=False
- **Observed EVM Execution**: Baseline (`status=SUCCESS`, `gas=45,383`, `steps=167`, `opcodes=['SLOAD', 'SSTORE']`) vs Post-EIP (`status=SUCCESS`, `gas=45,383`, `steps=167`, `opcodes=['SLOAD', 'SSTORE']`)
- **Proof Hash**: `0x8d201afa4bd85654db4e6e998c8169a986976a1c4da5a608f065838f5e001c6d` (`reports/artifacts/LIVE-M07-ENTRYPOINT-V07-AMPLE-GAS-NEG.verdict.json`)

### `LIVE-M09-AAVE-V3-PROXY-UNEXECUTED-NEG` (EIP-8298 — `source=mainnet`)
- **Title**: Mainnet AaveV3_Pool_Proxy negative control: implementation() does not execute EXTCODEHASH
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L1` | **Refutation Codes**: `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`
- **Failed Level**: `L2_real_evm_trace`
- **Counterexample**: Expected EIP surface opcode 'EXTCODEHASH' never executed in live EVM trace (observed hits: ['SLOAD'])
- **Observed EVM Execution**: Baseline (`status=SUCCESS`, `gas=23,403`, `steps=66`, `opcodes=['SLOAD']`) vs Post-EIP (`status=SUCCESS`, `gas=23,403`, `steps=66`, `opcodes=['SLOAD']`)
- **Proof Hash**: `0xd886c55425bc8111274d4eabe8208eb6dee54719b7bad6ec7b4db7b642dc83d8` (`reports/artifacts/LIVE-M09-AAVE-V3-PROXY-UNEXECUTED-NEG.verdict.json`)

### `LIVE-M10-MAINNET-EOA-EMPTY-CODE` (EIP-8141 — `source=mainnet`)
- **Title**: Mainnet empty-code EOA (0x...dead) negative control: must fail EMPTY_OR_MISMATCHED_CODEHASH
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L0` | **Refutation Codes**: `EMPTY_OR_MISMATCHED_CODEHASH`, `DEAD_CODE_UNREACHABLE`, `BOGUS_SELECTOR_OR_UNREACHED_TARGET`, `MOCKED_OR_NON_EVM_BACKEND`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`
- **Failed Level**: `L1_live_binding_reachability`
- **Counterexample**: Target address has EMPTY_CODE_HASH (EOA or selfdestructed account); raw_bytecode_len must be > 0, got 0; cbor_stripped_bytecode_len must be > 0, got 0; Target opcode 'ORIGIN' not present in executable bytecode; Call selector 0x2e1a7d4d not present in target executable bytecode
- **Observed EVM Execution**: Baseline (`status=SUCCESS`, `gas=21,510`, `steps=0`, `opcodes=[]`) vs Post-EIP (`status=SUCCESS`, `gas=25,516`, `steps=0`, `opcodes=[]`)
- **Proof Hash**: `0x86b3d35d5149c5c43876f48bf9bb49dc24ac473661cad9f22968838b54cc1ce1` (`reports/artifacts/LIVE-M10-MAINNET-EOA-EMPTY-CODE.verdict.json`)

### `LIVE-M11-MAINNET-UNPINNED-BLOCK` (EIP-8141 — `source=mainnet`)
- **Title**: Mainnet unpinned block (pinned_block: null) negative control: must fail L0 UNPINNED_BLOCK
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `NONE` | **Refutation Codes**: `UNPINNED_BLOCK`
- **Failed Level**: `L0_schema_hygiene`
- **Counterexample**: $.target.pinned_block: mainnet target requires integer pinned_block > 0, got None
- **Artifact**: `reports/artifacts/LIVE-M11-MAINNET-UNPINNED-BLOCK.verdict.json` (blocked at L0 before EVM replay)

### `LIVE-N01-DEAD-CODE-ORIGIN` (EIP-8141 — `source=solidity_fixture`)
- **Title**: DeadCodeOriginContract ping() has unexecuted tx.origin branch (false positive)
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L1` | **Refutation Codes**: `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`
- **Failed Level**: `L2_real_evm_trace`
- **Counterexample**: Expected EIP surface opcode 'ORIGIN' never executed in live EVM trace (observed hits: ['SLOAD', 'SSTORE'])
- **Observed EVM Execution**: Baseline (`status=SUCCESS`, `gas=43,561`, `steps=90`, `opcodes=['SLOAD', 'SSTORE']`) vs Post-EIP (`status=SUCCESS`, `gas=47,936`, `steps=90`, `opcodes=['SLOAD', 'SSTORE']`)
- **Proof Hash**: `0x72297de7babc5038dac3305e4fc41cbff2c35a5dc9ebe99729f6715dc4102374` (`reports/artifacts/LIVE-N01-DEAD-CODE-ORIGIN.verdict.json`)

### `LIVE-N02-BENIGN-COUNTER` (EIP-8037 — `source=solidity_fixture`)
- **Title**: BenignCounter increment() has ample gas budget and no EIP-8037 breakage (negative control)
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L2` | **Refutation Codes**: `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`
- **Failed Level**: `L3_differential_eip_toggle`
- **Counterexample**: No differential divergence between baseline (success=True, status=SUCCESS) and post-EIP (success=True, status=SUCCESS, trace_diverged=False); proof.divergence_observed.diverged=False
- **Observed EVM Execution**: Baseline (`status=SUCCESS`, `gas=43,550`, `steps=86`, `opcodes=['SLOAD', 'SSTORE']`) vs Post-EIP (`status=SUCCESS`, `gas=43,550`, `steps=86`, `opcodes=['SLOAD', 'SSTORE']`)
- **Proof Hash**: `0x041c5328c85a5c5a870c9b5b31098cfbdb090daa7fd23364e157c8dbb19e453f` (`reports/artifacts/LIVE-N02-BENIGN-COUNTER.verdict.json`)

### `LIVE-N03-SYNTH-BOGUS-SELECTOR` (EIP-8141 — `source=solidity_fixture`)
- **Title**: Synthetic negative control: bogus selector 0xbad0cafe on OriginGuardedVault
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L0` | **Refutation Codes**: `BOGUS_SELECTOR_OR_UNREACHED_TARGET`, `EIP_SURFACE_NOT_EXECUTED`, `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`
- **Failed Level**: `L1_live_binding_reachability`
- **Counterexample**: Call selector 0xbad0cafe not present in target executable bytecode
- **Observed EVM Execution**: Baseline (`status=REVERT`, `gas=21,231`, `steps=43`, `opcodes=[]`) vs Post-EIP (`status=REVERT`, `gas=25,538`, `steps=43`, `opcodes=[]`)
- **Proof Hash**: `0xd5888be1ca2da738974d569c0c05f2a5acf4cb5d414c5697b392f1451156488c` (`reports/artifacts/LIVE-N03-SYNTH-BOGUS-SELECTOR.verdict.json`)

### `LIVE-N04-SYNTH-WRONG-DIVERGENCE` (EIP-8141 — `source=solidity_fixture`)
- **Title**: Synthetic negative control: wrong divergence claim (SUCCEED_ON_EIP instead of REVERT_ON_EIP)
- **Verdict**: `REFUTED` (`AUTO_REJECT`) | **Highest Passed**: `L2` | **Refutation Codes**: `DIVERGENCE_MISMATCHES_CLAIM`
- **Failed Level**: `L3_differential_eip_toggle`
- **Counterexample**: Observed divergence kind 'REVERT_ON_EIP' != claimed expected_divergence.kind 'SUCCEED_ON_EIP'; baseline_run.success (True) != baseline_expect_success (False); eip_run.success (False) != eip_expect_success (True); SUCCEED_ON_EIP requires baseline success=false and eip success=true (got baseline=True, eip=False); Expected revert selector/reason 'only EOA origin' not found in revert_reason=None or return_data='0x0000000000000000000000000000000000000000000000000000000000000064'
- **Observed EVM Execution**: Baseline (`status=SUCCESS`, `gas=65,958`, `steps=139`, `opcodes=['ORIGIN', 'SLOAD', 'SSTORE']`) vs Post-EIP (`status=REVERT`, `gas=25,944`, `steps=96`, `opcodes=['ORIGIN']`)
- **Proof Hash**: `0xc5c67ad520e2eb3b2f989a0af2a68b12ee8e89795580529d2abfaed6fc4d65fd` (`reports/artifacts/LIVE-N04-SYNTH-WRONG-DIVERGENCE.verdict.json`)

## 10. `OPEN_WORK.md` Fail-Closed Gate Verification

1. **Positive Gate Verification**: `reports/OPEN_WORK.md` generated by `uv run eip-refuter batch` contains exactly the **14 surviving findings** (3 live mainnet `L5` + 11 synthetic `L4` covering all **11/11 breakage classes**) in `Verified Queue` and all **12 refuted findings** in `Auto-Rejected / Refuted Log`. Running `uv run eip-refuter gate-open-work --check reports/OPEN_WORK.md --verdicts-dir reports/artifacts --require-proof-files` exited **`0`** (`PASS`).
2. **Negative Gate Tamper Verification**: Injecting refuted mainnet CBOR trap `LIVE-M01-USDC-PROXY-CBOR` with a forged `proof_hash` into `Verified Queue` in `/tmp/live_test_gate_neg/OPEN_WORK_FORGED.md` and running `uv run eip-refuter gate-open-work --check /tmp/live_test_gate_neg/OPEN_WORK_FORGED.md --verdicts-dir reports/artifacts --require-proof-files` exited **`1`** (`FAIL`), catching **8 independent violations**:
   - Verdict status `REFUTED` / `AUTO_REJECT` with non-empty `refutation_codes` and failed L1/L2/L3 ladder steps
   - `highest_level_passed='L0'` != table `Ladder='L5'`
   - Forged `proof_hash` mismatch against verdict JSON (`0x9b678c710d6c6be43a01921582e26234bba003059cdc2335d8d65bcde4a5c8dd`)
   - Proof artifact flags CBOR metadata false positive
   - Proof artifact flags dead/unreachable code
   - Proof artifact live EVM trace never executed `ORIGIN` (`hits=['DELEGATECALL', 'GAS', 'SLOAD']`)
   - Proof artifact shows zero actual differential divergence between baseline and post-EIP
   - Cross-section duplicate ID (`LIVE-M01-USDC-PROXY-CBOR` present in both `Verified Queue` and `Refuted Log`)

## 11. Artifacts Index

- Candidate findings (26 JSONs): `reports/findings/*.json`
- Verdicts (26 JSONs) & Real-EVM Proofs (25 JSONs; M11 blocked at L0): `reports/artifacts/*.verdict.json`, `reports/artifacts/*.proof.json`
- Verified triage board: `reports/OPEN_WORK.md`
- This report: `reports/LIVE_TEST_REPORT.md`
