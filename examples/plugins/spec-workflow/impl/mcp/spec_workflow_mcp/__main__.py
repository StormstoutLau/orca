from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from . import __version__
from . import spec_service
from .errors import SpecError


def _serve() -> None:
    # Lazy: the MCP SDK import costs ~1s on Windows; CLI subcommands do not need it.
    from .mcp_server import main as serve

    serve()


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--root", default=None)
    parser.add_argument("--batches-dir", dest="batches_dir", default=None)
    parser.add_argument("--batch", default=None)
    parser.add_argument("--active", default=None)
    parser.add_argument("--json", action="store_true")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="spec_workflow_mcp")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("serve", help="run the stdio MCP server")

    for name in ("status", "step"):
        item = sub.add_parser(name)
        _add_common(item)

    evidence = sub.add_parser("evidence")
    _add_common(evidence)
    evidence.add_argument("--limit", type=int, default=20)

    gate = sub.add_parser("gate")
    _add_common(gate)
    gate.add_argument("--name", required=True)
    gate.add_argument("--timeout-ms", dest="timeout_ms", type=int, default=120_000)

    audit = sub.add_parser("audit")
    _add_common(audit)
    audit.add_argument("--phase", default="all")
    audit.add_argument("--timeout-ms", dest="timeout_ms", type=int, default=120_000)

    append = sub.add_parser("append-evidence")
    _add_common(append)
    append.add_argument("--stdin", action="store_true")

    importer = sub.add_parser("import-rpc-evidence")
    _add_common(importer)
    importer.add_argument("--path", required=True)
    importer.add_argument(
        "--station",
        default=None,
        help="fallback station when the run record has none (recorded as stationSource=explicit)",
    )

    ocr = sub.add_parser("import-ocr-evidence")
    _add_common(ocr)
    ocr.add_argument("--path", required=True)

    quality = sub.add_parser("ocr-quality")
    _add_common(quality)
    quality.add_argument("--run", action="append", dest="runs", default=None)
    quality.add_argument("--adjudication", default="")
    quality.add_argument("--run-metrics", dest="run_metrics", default="")

    return parser


def _print(value: Any, as_json: bool) -> None:
    if as_json:
        print(json.dumps(value, ensure_ascii=False, indent=2))
        return
    if isinstance(value, dict):
        print(json.dumps(value, ensure_ascii=False, indent=2))
    elif isinstance(value, list):
        print(json.dumps(value, ensure_ascii=False, indent=2))
    else:
        print(value)


def main(argv: list[str] | None = None) -> int:
    args_list = list(sys.argv[1:] if argv is None else argv)
    if not args_list:
        _serve()
        return 0
    parser = _parser()
    args = parser.parse_args(args_list)
    if args.command is None:
        _serve()
        return 0
    if args.command == "serve":
        _serve()
        return 0

    try:
        if args.command == "status":
            value = spec_service.status(args.root, args.batch, args.active, args.batches_dir)
        elif args.command == "step":
            value = spec_service.step(args.root, args.batch, args.active, args.batches_dir)
        elif args.command == "evidence":
            value = spec_service.evidence(args.root, args.batch, args.active, args.limit, args.batches_dir)
        elif args.command == "gate":
            value = spec_service.gate(
                args.root, args.batch, args.active, args.name, args.timeout_ms, args.batches_dir
            )
        elif args.command == "audit":
            value = spec_service.audit(
                args.root, args.batch, args.active, args.phase, args.timeout_ms, args.batches_dir
            )
        elif args.command == "append-evidence":
            payload = json.loads(sys.stdin.read() or "{}")
            value = spec_service.append_evidence(
                args.root, args.batch, args.active, payload, args.batches_dir
            )
        elif args.command == "import-rpc-evidence":
            value = spec_service.import_rpc_evidence(
                args.root, args.batch, args.active, args.path, args.station, args.batches_dir
            )
        elif args.command == "import-ocr-evidence":
            value = spec_service.import_ocr_evidence(
                args.root, args.batch, args.active, args.path, args.batches_dir
            )
        elif args.command == "ocr-quality":
            value = spec_service.ocr_quality(
                args.root,
                args.batch,
                args.active,
                args.runs,
                args.adjudication,
                args.run_metrics,
                args.batches_dir,
            )
        else:
            parser.error(f"unknown command: {args.command}")
            return 2
    except SpecError as exc:
        print(json.dumps(exc.to_dict(), ensure_ascii=False), file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(json.dumps({"code": "MCP_INVALID_INPUT", "message": str(exc)}), file=sys.stderr)
        return 2

    _print(value, args.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
