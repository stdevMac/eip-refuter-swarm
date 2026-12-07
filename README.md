# 01-eip-refuter-swarm

Adversarial EVM refutation engine, L0–L5 verification ladder, and fail-closed `OPEN_WORK.md` triage gate for Ethereum contract breakage claims targeting **EIP-8141**, **EIP-8298**, and **EIP-8037**.

- Live End-to-End Verification Report: [`reports/LIVE_TEST_REPORT.md`](reports/LIVE_TEST_REPORT.md)
- Live Fail-Closed Triage Board: [`reports/OPEN_WORK.md`](reports/OPEN_WORK.md)

---

## Why This Exists

Automated EIP impact scanners surface hundreds of candidate contract breakage claims, yet human triage capacity is the real bottleneck:

- **`barnabemonnot/quick-slots-check` (`HUNTING.md`, `RATING.md`)**: Demonstrated that static bytecode scanning floods protocol reviewers with false positives—half of top hits were dead/unreachable code or Solidity CBOR metadata bytes (e.g. `0x32` / `ORIGIN` inside `USDC_Proxy`'s metadata tail), and 7 of 20 top `BREAKS` calls were refuted upon inspection. This repo adopts pinned-block live binding, `I/T/R` axes, `BREAKS/DRIFTS/BENIGN` classification, strict zero-dep schema validation, and the Ethlabs Week 18 `OPEN_WORK.md` board model.
- **`stdevMac/maintainer-skills` (`agents/refuter.md`, `test-ladder.md`)**: Enforces an **adversarial, fail-closed refuter posture**—assume every finding is false (`REFUTED`) until proven by real, deterministic differential EVM execution through an L0–L5 evidence ladder.
- **Nethermind `nevm` (`NethermindEth/nethermind#16632`)**: Pairs Foundry (`forge`/`anvil`/`cast` real `revm`) as the always-available local real-EVM backend with a pluggable Nethermind `nevm` **ABI v2** (`ABI_VERSION = 2` / `nevm.abi_version()`) Python binding adapter (`nevm.Engine`, `Block`, `Tx`, `ExecStatus`, `Result`) supporting both bundled package `libnevm` and `NEVM_LIB_DIR` discovery, enabling L5 cross-backend consensus when native `nevm` binaries are present.

---

## Architecture

Zero third-party Python runtime dependencies (Python 3.12+ stdlib only; `pytest` dev-only).

```text
CandidateFinding JSON
        │
        ▼
[L0] src/refuter/schema_validator.py   ── fail ──▶ REFUTED (INVALID_SCHEMA / UNPINNED_BLOCK)
        │ pass
        ▼
     src/replay/engine.py              ── error ─▶ INCONCLUSIVE + AUTO_REJECT (RPC_OR_ENV_UNAVAILABLE)
     (Foundry real EVM / nevm ABI v2)
        │ emits cryptographically hashed ReplayProof
        ▼
[L1-L5] src/refuter/ladder.py + adversary_checks.py
        │
        ├── SURVIVES (ALLOW_OPEN_WORK) ──▶ OPEN_WORK.md :: Verified Queue
        └── REFUTED  (AUTO_REJECT)     ──▶ OPEN_WORK.md :: Auto-Rejected / Refuted Log
                                                    │
                                                    ▼
                                  eip-refuter gate-open-work --check
                                  (cryptographically verifies every row)
```

Strict separation of concerns:
- **`src/replay/`** executes real EVM differential runs and emits raw, canonically hashed `ReplayProof` witnesses (canonicalizing ephemeral `--port` to `--port 0` for cross-process byte-identical `proof_hash` determinism). It never decides `SURVIVES` vs `REFUTED`.
- **`src/refuter/`** trusts nothing in `CandidateFinding` or `ReplayProof`. It verifies the canonical `proof_hash`, cross-checks candidate↔proof binding (`finding_id`, `eip`, `breakage_class`, `calldata_sha256`, `selector`, `caller`, `origin`, `target_address`, `local_bytecode` Keccak-256), enforces CBOR-stripped CFG reachability, rejects mocked/zero-step backends, independently recomputes baseline-vs-post-EIP divergence, enforces 2x determinism + mutant control, and gates `OPEN_WORK.md` fail-closed.

---

## L0–L5 Verification Ladder

| Level | Gate | What Is Verified |
|---|---|---|
| **L0** | `L0_schema_hygiene` | Zero-dep JSON Schema validation (`additionalProperties: false`), EIP↔breakage-class compatibility, selector↔calldata prefix match, and mandatory `pinned_block > 0` for `mainnet` targets. |
| **L1** | `L1_live_binding_reachability` | Canonical SHA-256 `proof_hash` integrity, candidate↔proof binding (`finding_id`, `eip`, `breakage_class`, `call_binding`, `source`, `pinned_block`, `target_address`, `local_bytecode` Keccak-256), non-empty / matching `onchain_code_hash`, CBOR metadata stripping, CFG reachability from `PC=0`, and selector presence. |
| **L2** | `L2_real_evm_trace` | Approved real EVM backend (`foundry` or `nevm`), `is_real_evm == true`, real versioned engine binary, `trace_step_count > 0`, `gas_used >= 21000`, non-zero digests, target & selector reached (with strict EIP-3607 origin-gate early-rejection handling for `EOA_KEY_RETIREMENT_EIP3607` post-EIP only), and expected EIP opcode hit in live trace. |
| **L3** | `L3_differential_eip_toggle` | Independent verification that `baseline_run != eip_run` (including trace digest divergence) and observed divergence matches `expected_divergence` (`REVERT_ON_EIP`, `SUCCEED_ON_EIP`, `STATE_DIFF_DIVERGENCE`, `RETURN_DATA_DIVERGENCE`, or `GASLEFT_UNDERFLOW` with `Panic(0x11)`). |
| **L4** | `L4_determinism_and_mutant` | `repeat_runs >= 2` with byte-identical baseline & post-EIP digests matching the reported runs, plus mutant control re-execution restoring exact baseline trace digest. |
| **L5** | `L5_mainnet_or_cross_backend` | **Required (`PASS`) for mainnet targets** (pinned block + non-zero block hash + RPC provenance). Optional (`SKIPPED`) for local/synthetic fixtures unless a second distinct real-EVM backend (`nevm` ABI v2) confirms consensus (`PASS`). |

Policy: **Mainnet findings require L0–L5 `PASS`. Synthetic/local findings require L0–L4 `PASS`.** Any failure or error maps to `gate_action: "AUTO_REJECT"`.

---

## Supported EIPs & Breakage Classes (11 / 11 Covered)

All 11 breakage classes across EIP-8141, EIP-8298, and EIP-8037 have real Solidity targets, replay fixtures, offline full-stack EVM integration tests, and live report coverage:

| EIP | Breakage Class | Semantics Tested | Default Surface Opcode |
|---|---|---|---|
| **EIP-8141** | `ORIGIN_SEMANTICS` | `tx.origin` becomes `ENTRY_POINT` (`0x...00aa`) inside frame transactions, breaking `tx.origin == msg.sender` guards. | `ORIGIN` |
| **EIP-8141** | `VERIFY_STATICCALL` | Validation frame runs in read-only (`STATICCALL`) context, breaking state writes during verification. | `SSTORE` |
| **EIP-8141** | `VERIFY_GAS_CAP` | Validation frame capped by EIP-8141 `verify_gas_cap` (default `100_000`), causing OOG on heavy verification logic. | `SSTORE` |
| **EIP-8141** | `GASPRICE_LOWER_BOUND` | Effective `GASPRICE` drops below contract-enforced lower bound in sponsored/frame transactions. | `GASPRICE` |
| **EIP-8298** | `EXTCODEHASH_MUTATION` | `SETCODEFROM` (`0xA7`) mutates account `EXTCODEHASH`, breaking codehash-pinned registries. | `EXTCODEHASH` |
| **EIP-8298** | `DEFERRED_CODEHASH_READ` | Deferred end-of-tx code adoption leaves same-tx `EXTCODEHASH` equal to old hash while next-tx reads new hash (or rejects same-tx created source). | `EXTCODEHASH` |
| **EIP-8298** | `EOA_KEY_RETIREMENT_EIP3607` | After EOA adopts code via `SETCODEFROM`, EIP-3607 rejects subsequent legacy EOA-originated transactions via origin-gate `EXTCODESIZE` check. | `EXTCODESIZE` (gate) |
| **EIP-8298** | `ETH_RECEIVE_HOOK_BREAK` | EOA adopting non-payable bytecode causes plain ETH transfers (`CALL` with empty calldata) to revert. | `CALL` |
| **EIP-8037** | `STATE_CREATION_OOG` | Increased state creation gas (`cpsb` pricing) causes fixed-stipend storage/account creation paths to run out of gas. | `SSTORE` |
| **EIP-8037** | `GASLEFT_UNDERFLOW_REFILL` | Reservoir refill after transient storage creation makes `gasAfter > gasBefore`, triggering Solidity `Panic(0x11)` arithmetic underflow on `gasBefore - gasleft()`. | `GAS` |
| **EIP-8037** | `INNER_OOG_OUTER_RESERVOIR` | Inner subcall hits OOG under EIP-8037 state-creation pricing while outer caller retains reservoir gas and observes subcall failure / state divergence. | `SSTORE` |

---

## Threat Model & Fail-Closed Invariants

Every adversarial bypass vector is deterministically caught and auto-rejected:

| Attack Vector | Refutation Code(s) |
|---|---|
| Opcode byte only in Solidity CBOR metadata tail (e.g. `USDC_Proxy` `0x32`) | `CBOR_METADATA_FALSE_POSITIVE` |
| Unreachable dead branch (`if (false)`) or unexecuted EIP opcode | `DEAD_CODE_UNREACHABLE`, `EIP_SURFACE_NOT_EXECUTED` |
| Fake/mocked backend, `is_real_evm: false`, `trace_step_count == 0`, `gas_used < 21000` | `MOCKED_OR_NON_EVM_BACKEND` |
| Tampered `ReplayProof`, bad `proof_hash`, or cross-finding proof replay | `PROOF_HASH_TAMPERED` |
| Identical behavior before & after EIP toggle (or mutant control fails to restore baseline) | `NO_DIVERGENCE_BEFORE_AFTER_TOGGLE`, `DIVERGENCE_MISMATCHES_CLAIM`, `MUTANT_CONTROL_FAILED` |
| Unpinned `"latest"`/`0`/`null` mainnet block or flaky nondeterministic digests | `UNPINNED_BLOCK`, `NONDETERMINISTIC_REPLAY` |
| EOA empty codehash, mismatched `expected_code_hash`, bogus selector, unreached target | `EMPTY_OR_MISMATCHED_CODEHASH`, `BOGUS_SELECTOR_OR_UNREACHED_TARGET` |
| RPC timeout, `forge` crash, missing `nevm` library (never fail-open!) | `RPC_OR_ENV_UNAVAILABLE` (`INCONCLUSIVE` → `AUTO_REJECT`) |
| Corrupted `OPEN_WORK.md` headers, forged rows, duplicate batch `finding_id`s, or cross-section duplicate IDs | Rejected by `gate-open-work --check` (exit `1`) / `batch` (exit `2`) |

Canonical `proof_hash` specification:
```python
"0x" + hashlib.sha256(
    json.dumps({k: v for k, v in proof.items() if k != "proof_hash"},
               sort_keys=True, separators=(",", ":")).encode("utf-8")
).hexdigest()
```

---

## Quickstart & CLI Usage

### Install (via `uv`)

```bash
uv sync --dev
```

### Run Tests (Offline vs Live)

```bash
# Offline CI suite (no internet/RPC required — runs Foundry harnesses, unit tests, and full-stack Anvil integration tests)
forge test -vv
uv run pytest -v -m "not live"

# Live Ethereum Mainnet + Sourcify v2 tests (requires archive RPC access)
uv run pytest -v -m live

# Enforce the fail-closed cryptographic gate on the committed live report board
uv run eip-refuter gate-open-work \
  --check reports/OPEN_WORK.md \
  --verdicts-dir reports/artifacts \
  --require-proof-files
```

### Nethermind `nevm` ABI v2 Cross-Backend Setup (Optional L5 Consensus)

When Nethermind PR `#16632` (`nevm` Python bindings exposing `ABI_VERSION = 2` / `nevm.abi_version()` and `nevm.Engine`) is installed (with either the bundled package `libnevm` shared library or `NEVM_LIB_DIR` pointing to `libnevm.so` / `libnevm.dylib`), pass `--secondary-backend nevm` to `verify` or `batch` for L5 dual-EVM consensus:

```bash
NEVM_LIB_DIR=/path/to/libnevm uv run eip-refuter verify \
  --finding fixtures/replay/eip8141_origin_guarded_vault.json \
  --backend foundry \
  --secondary-backend nevm
```

If `nevm` is requested but unavailable, the harness fails closed with `INCONCLUSIVE` / `RPC_OR_ENV_UNAVAILABLE` (exit `2`).

### CLI Commands (`eip-refuter`)

```bash
# 1. Live adversarial verification (always executes real EVM via src.replay.engine)
uv run eip-refuter verify \
  --finding fixtures/replay/eip8141_origin_guarded_vault.json \
  --backend foundry \
  --out-dir artifacts/

# 2. Batch verify a directory (or explicit --finding paths) and generate OPEN_WORK.md
uv run eip-refuter batch \
  --findings-dir fixtures/replay/ \
  --out-dir artifacts/ \
  --open-work OPEN_WORK.md

# 3. Fail-closed OPEN_WORK.md gate check (CI / GitHub board protection)
uv run eip-refuter gate-open-work \
  --check OPEN_WORK.md \
  --verdicts-dir artifacts/ \
  --require-proof-files

# 4. Render OPEN_WORK.md from existing verdict artifacts (auto self-checks)
uv run eip-refuter gate-open-work \
  --render \
  --verdicts-dir artifacts/ \
  --output OPEN_WORK.md

# 5. Execute raw real-EVM differential replay and output ReplayProof JSON
uv run eip-refuter replay \
  --finding fixtures/replay/eip8141_origin_guarded_vault.json \
  --out artifacts/sample.proof.json

# 6. Strictly audit a standalone ReplayProof artifact
uv run eip-refuter audit-proof \
  --finding fixtures/refuter/valid_eip8141_mainnet.finding.json \
  --proof fixtures/refuter/valid_eip8141_mainnet.proof.json \
  --json
```

### Exit Codes

- `verify` / `audit-proof`: `0` = `SURVIVES`, `1` = `REFUTED`, `2` = `INCONCLUSIVE` or I/O error.
- `batch`: `0` = all findings evaluated cleanly (`SURVIVES`/`REFUTED`), `2` = one or more `INCONCLUSIVE` (RPC/env error) verdicts, duplicate `finding_id`, or fatal I/O error.
- `replay`: `0` = real-EVM `ReplayProof` emitted, `2` = input or replay execution error.
- `gate-open-work --check`: `0` = every `Verified Queue` entry verified cleanly, `1` = any forgery, tampering, header corruption, cross-section duplicate, or policy violation detected.

---

## JSON Schemas & Reports

- [`schemas/candidate_finding.schema.json`](schemas/candidate_finding.schema.json)
- [`schemas/replay_proof.schema.json`](schemas/replay_proof.schema.json)
- [`schemas/refutation_verdict.schema.json`](schemas/refutation_verdict.schema.json)
- [`reports/LIVE_TEST_REPORT.md`](reports/LIVE_TEST_REPORT.md)
- [`reports/OPEN_WORK.md`](reports/OPEN_WORK.md)
