"""Command-line interface for `eip-refuter`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Sequence
from urllib.parse import urlparse

from src.refuter.harness import audit_proof, evaluate_batch, refute_finding
from src.refuter.ladder import sanitize_finding_id
from src.refuter.open_work import (
    check_open_work,
    load_verdicts_from_dir,
    render_open_work,
)


def _validate_rpc_url(rpc_url: str | None) -> str | None:
    if rpc_url is None:
        return None
    stripped = rpc_url.strip()
    if not stripped or stripped.startswith("-"):
        raise ValueError(f"Invalid --rpc-url: {rpc_url!r}")
    parsed = urlparse(stripped)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(
            f"--rpc-url must use http:// or https:// with a valid host, got {rpc_url!r}"
        )
    return stripped


def _read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _verdict_exit_code(verdict: dict[str, Any]) -> int:
    status = verdict.get("verdict")
    if status == "SURVIVES":
        return 0
    if status == "REFUTED":
        return 1
    return 2


def _print_verdict_summary(verdict: dict[str, Any], *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(verdict, indent=2, sort_keys=True))
        return

    fid = verdict.get("finding_id")
    eip = verdict.get("eip")
    status = verdict.get("verdict")
    gate = verdict.get("gate_action")
    lvl = verdict.get("highest_level_passed")
    codes = ", ".join(verdict.get("refutation_codes") or []) or "NONE"
    print(f"[{status}] {fid} ({eip}) | gate={gate} | highest={lvl} | codes={codes}")
    cex = verdict.get("counterexample")
    if isinstance(cex, dict) and cex.get("summary"):
        print(f"  counterexample ({cex.get('failed_level')}): {cex.get('summary')}")


def _cmd_verify(args: argparse.Namespace) -> int:
    try:
        rpc_url = _validate_rpc_url(args.rpc_url)
        candidate = _read_json(args.finding)
    except Exception as exc:
        print(f"ERROR: failed to load finding/options {args.finding}: {exc}", file=sys.stderr)
        return 2

    proof_out = Path(args.proof_out) if args.proof_out else None
    verdict_out = Path(args.verdict_out) if args.verdict_out else None
    if args.out_dir:
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        raw_fid = candidate.get("finding_id") if isinstance(candidate, dict) else None
        safe_fid = sanitize_finding_id(raw_fid, fallback="UNKNOWN")
        if proof_out is None:
            proof_out = out_dir / f"{safe_fid}.proof.json"
        if verdict_out is None:
            verdict_out = out_dir / f"{safe_fid}.verdict.json"

    verdict = refute_finding(
        candidate,
        backend=args.backend,
        rpc_url=rpc_url,
        work_dir=args.work_dir,
        proof_out_path=proof_out,
        verdict_out_path=verdict_out,
        secondary_backend=args.secondary_backend,
    )
    _print_verdict_summary(verdict, as_json=args.json)
    return _verdict_exit_code(verdict)


def _cmd_batch(args: argparse.Namespace) -> int:
    try:
        rpc_url = _validate_rpc_url(args.rpc_url)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    finding_paths: list[Path] = []
    if args.findings_dir:
        fdir = Path(args.findings_dir)
        if not fdir.is_dir():
            print(f"ERROR: findings directory not found: {fdir}", file=sys.stderr)
            return 2
        finding_paths.extend(sorted(fdir.glob(args.glob)))
    if args.finding:
        finding_paths.extend(Path(p) for p in args.finding)

    if not finding_paths:
        print("ERROR: no candidate finding files provided", file=sys.stderr)
        return 2

    candidates: list[dict[str, Any]] = []
    for path in finding_paths:
        try:
            candidates.append(_read_json(path))
        except Exception as exc:
            print(f"ERROR: failed to load {path}: {exc}", file=sys.stderr)
            return 2

    try:
        verdicts = evaluate_batch(
            candidates,
            backend=args.backend,
            secondary_backend=args.secondary_backend,
            rpc_url=rpc_url,
            work_dir=args.work_dir,
            out_dir=args.out_dir,
            open_work_path=args.open_work,
        )
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    inconclusive = sum(1 for v in verdicts if v["verdict"] == "INCONCLUSIVE")
    if args.json:
        print(json.dumps(verdicts, indent=2, sort_keys=True))
    else:
        survives = sum(1 for v in verdicts if v["verdict"] == "SURVIVES")
        refuted = sum(1 for v in verdicts if v["verdict"] == "REFUTED")
        for v in verdicts:
            _print_verdict_summary(v, as_json=False)
        print(
            f"Summary: total={len(verdicts)} survives={survives} "
            f"refuted={refuted} inconclusive={inconclusive}"
        )
    return 2 if inconclusive > 0 else 0


def _cmd_gate_open_work(args: argparse.Namespace) -> int:
    if args.check:
        ok, violations = check_open_work(
            args.check,
            args.verdicts_dir,
            require_proof_files=args.require_proof_files,
        )
        if ok:
            print(f"PASS: {args.check} verified against {args.verdicts_dir}")
            return 0
        print(
            f"FAIL: {args.check} rejected by fail-closed gate ({len(violations)} violation(s)):",
            file=sys.stderr,
        )
        for violation in violations:
            print(f"  - {violation}", file=sys.stderr)
        return 1

    if args.render:
        try:
            verdicts = load_verdicts_from_dir(args.verdicts_dir)
        except Exception as exc:
            print(f"ERROR: failed to load verdicts: {exc}", file=sys.stderr)
            return 2
        markdown = render_open_work(verdicts, verdicts_dir=args.verdicts_dir)
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(markdown, encoding="utf-8")

        ok, violations = check_open_work(
            out_path,
            args.verdicts_dir,
            require_proof_files=args.require_proof_files,
        )
        if not ok:
            print(
                f"ERROR: rendered {out_path} failed self-check: {violations}",
                file=sys.stderr,
            )
            return 1
        print(f"Rendered and verified {out_path} ({len(verdicts)} verdict(s))")
        return 0

    print("ERROR: specify either --check <OPEN_WORK.md> or --render", file=sys.stderr)
    return 2


def _cmd_replay(args: argparse.Namespace) -> int:
    try:
        rpc_url = _validate_rpc_url(args.rpc_url)
        candidate = _read_json(args.finding)
    except Exception as exc:
        print(f"ERROR: failed to load finding/options {args.finding}: {exc}", file=sys.stderr)
        return 2

    try:
        from src.replay.engine import run_replay

        proof = run_replay(
            candidate,
            backend=args.backend,
            rpc_url=rpc_url,
            work_dir=args.work_dir,
        )
    except Exception as exc:
        print(f"ERROR: replay failed ({type(exc).__name__}): {exc}", file=sys.stderr)
        return 2

    rendered = json.dumps(proof, indent=2, sort_keys=True)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)
    return 0


def _cmd_audit_proof(args: argparse.Namespace) -> int:
    try:
        candidate = _read_json(args.finding)
        proof = _read_json(args.proof)
    except Exception as exc:
        print(f"ERROR: failed to load JSON input: {exc}", file=sys.stderr)
        return 2

    secondary_proof = None
    if args.secondary_proof:
        try:
            secondary_proof = _read_json(args.secondary_proof)
        except Exception as exc:
            print(
                f"ERROR: failed to load secondary proof {args.secondary_proof}: {exc}",
                file=sys.stderr,
            )
            return 2

    verdict = audit_proof(
        candidate,
        proof,
        proof_artifact=str(args.proof),
        secondary_proof=secondary_proof,
    )
    if args.verdict_out:
        out_path = Path(args.verdict_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(verdict, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    _print_verdict_summary(verdict, as_json=args.json)
    return _verdict_exit_code(verdict)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="eip-refuter",
        description="Adversarial EVM refutation engine and fail-closed OPEN_WORK gate.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # verify
    p_verify = sub.add_parser(
        "verify",
        help="Verify a CandidateFinding via live real-EVM differential replay (L0-L5).",
    )
    p_verify.add_argument("--finding", required=True, help="Path to CandidateFinding JSON")
    p_verify.add_argument(
        "--backend", default="foundry", choices=["foundry", "nevm"], help="Real EVM backend"
    )
    p_verify.add_argument(
        "--secondary-backend",
        default=None,
        choices=["foundry", "nevm"],
        help="Optional second backend for L5 cross-backend consensus",
    )
    p_verify.add_argument("--rpc-url", default=None, help="Override mainnet RPC URL")
    p_verify.add_argument("--work-dir", default=None, help="Optional workspace directory")
    p_verify.add_argument(
        "--out-dir", default=None, help="Write <id>.proof.json and <id>.verdict.json here"
    )
    p_verify.add_argument("--proof-out", default=None, help="Explicit ReplayProof output path")
    p_verify.add_argument(
        "--verdict-out", default=None, help="Explicit RefutationVerdict output path"
    )
    p_verify.add_argument("--json", action="store_true", help="Print full verdict JSON")
    p_verify.set_defaults(func=_cmd_verify)

    # batch
    p_batch = sub.add_parser(
        "batch",
        help="Verify a directory/list of CandidateFindings and optionally render OPEN_WORK.md.",
    )
    p_batch.add_argument("--findings-dir", default=None, help="Directory of finding JSONs")
    p_batch.add_argument("--glob", default="*.json", help="Glob pattern inside --findings-dir")
    p_batch.add_argument(
        "--finding", action="append", default=None, help="Additional finding JSON path(s)"
    )
    p_batch.add_argument(
        "--backend", default="foundry", choices=["foundry", "nevm"], help="Real EVM backend"
    )
    p_batch.add_argument(
        "--secondary-backend",
        default=None,
        choices=["foundry", "nevm"],
        help="Optional second backend for L5 cross-backend consensus",
    )
    p_batch.add_argument("--rpc-url", default=None, help="Override mainnet RPC URL")
    p_batch.add_argument("--work-dir", default=None, help="Optional workspace directory")
    p_batch.add_argument("--out-dir", default=None, help="Directory for proof/verdict artifacts")
    p_batch.add_argument("--open-work", default=None, help="Render OPEN_WORK.md to this path")
    p_batch.add_argument("--json", action="store_true", help="Print JSON list of verdicts")
    p_batch.set_defaults(func=_cmd_batch)

    # gate-open-work
    p_gate = sub.add_parser(
        "gate-open-work",
        help="Render OPEN_WORK.md from verdicts or strictly verify an existing OPEN_WORK.md.",
    )
    mode = p_gate.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", metavar="OPEN_WORK_MD", help="Verify OPEN_WORK.md fail-closed")
    mode.add_argument("--render", action="store_true", help="Render OPEN_WORK.md from verdicts")
    p_gate.add_argument(
        "--verdicts-dir", required=True, help="Directory containing *.verdict.json artifacts"
    )
    p_gate.add_argument(
        "--output", default="OPEN_WORK.md", help="Output path when using --render"
    )
    p_gate.add_argument(
        "--require-proof-files",
        action="store_true",
        default=True,
        help="Require verified <id>.proof.json for every Verified Queue entry (enabled by default)",
    )
    p_gate.set_defaults(func=_cmd_gate_open_work)

    # replay
    p_replay = sub.add_parser(
        "replay",
        help="Execute raw real-EVM differential replay and emit ReplayProof JSON.",
    )
    p_replay.add_argument("--finding", required=True, help="Path to CandidateFinding JSON")
    p_replay.add_argument(
        "--backend", default="foundry", choices=["foundry", "nevm"], help="Real EVM backend"
    )
    p_replay.add_argument("--rpc-url", default=None, help="Override mainnet RPC URL")
    p_replay.add_argument("--work-dir", default=None, help="Optional workspace directory")
    p_replay.add_argument("--out", default=None, help="Write ReplayProof JSON to file")
    p_replay.set_defaults(func=_cmd_replay)

    # audit-proof
    p_audit = sub.add_parser(
        "audit-proof",
        help="Strictly audit a standalone ReplayProof artifact against its CandidateFinding.",
    )
    p_audit.add_argument("--finding", required=True, help="Path to CandidateFinding JSON")
    p_audit.add_argument("--proof", required=True, help="Path to ReplayProof JSON")
    p_audit.add_argument(
        "--secondary-proof",
        default=None,
        help="Optional second backend ReplayProof JSON for L5 consensus",
    )
    p_audit.add_argument(
        "--verdict-out", default=None, help="Write RefutationVerdict JSON to file"
    )
    p_audit.add_argument("--json", action="store_true", help="Print full verdict JSON")
    p_audit.set_defaults(func=_cmd_audit_proof)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
