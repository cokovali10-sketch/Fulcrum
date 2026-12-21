"""CLI entry point for Fulcrum."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from fulcrum import __version__
from fulcrum.context_indexer import compress_symbols, index_directory
from fulcrum.mcp_server import FulcrumMcpServer
from fulcrum.registry import FulcrumRegistry
from fulcrum.scaffolder import CodeScaffolder
from fulcrum.skills_loader import load_skills_directory
from fulcrum.verifier import VerificationPipeline


def build_default_registry(skills_dir: Path | None = None) -> FulcrumRegistry:
    import os

    reg = FulcrumRegistry()
    if skills_dir is not None:
        target_dir = skills_dir
    elif os.environ.get("FULCRUM_SKILLS_DIR"):
        target_dir = Path(os.environ["FULCRUM_SKILLS_DIR"])
    else:
        bundled = Path(__file__).resolve().parent / "bundled_skills"
        repo_skills = Path(__file__).resolve().parents[2] / "skills"
        target_dir = bundled if bundled.exists() else repo_skills
    load_skills_directory(target_dir, reg)
    return reg


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="fulcrum", description="Fulcrum AI Agent Force-Multiplier")
    parser.add_argument("--version", action="version", version=f"fulcrum {__version__}")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("list", help="List registered skills and tools")
    sub.add_parser("doctor", help="Check Fulcrum environment and workspace health")
    sub.add_parser("status", help="Show Fulcrum status summary")

    search_p = sub.add_parser("search", help="Search skills and tools")
    search_p.add_argument("query", help="Search keyword")

    index_p = sub.add_parser("index", help="Index symbols in a directory")
    index_p.add_argument("path", nargs="?", default=".", help="Target directory")

    verify_p = sub.add_parser("verify", help="Run verification pipeline on a directory")
    verify_p.add_argument("path", nargs="?", default=".", help="Target directory")
    verify_p.add_argument("--no-pytest", action="store_true", help="Skip pytest")

    gen_p = sub.add_parser("generate", help="Generate a project template (fastapi, threejs, rust, go)")
    gen_p.add_argument("template", choices=["fastapi", "threejs", "rust", "go"], help="Template name")
    gen_p.add_argument("path", help="Target directory")

    sub.add_parser("mcp", help="Start stdio MCP server")

    args = parser.parse_args(argv)
    reg = build_default_registry()

    if args.command == "list":
        for s in reg.list_skills():
            print(f"[skill] {s.name} ({s.category}): {s.description}")
        return 0

    if args.command == "doctor":
        info = {
            "version": __version__,
            "python": sys.version.split()[0],
            "skills_loaded": len(reg.list_skills()),
            "cwd": str(Path.cwd()),
        }
        print(json.dumps(info, indent=2))
        return 0

    if args.command == "status":
        print(f"Fulcrum v{__version__} | skills={len(reg.list_skills())} | workspace={Path.cwd()}")
        return 0

    if args.command == "search":
        res = reg.search(args.query)
        for s in res["skills"]:
            print(f"[skill] {s.name}: {s.description}")
        for t in res["tools"]:
            print(f"[tool] {t.name}: {t.description}")
        return 0

    if args.command == "index":
        symbols = index_directory(Path(args.path).resolve())
        print(compress_symbols(symbols))
        return 0

    if args.command == "verify":
        pipeline = VerificationPipeline(Path(args.path))
        results = pipeline.run_all(include_pytest=not args.no_pytest)
        all_ok = True
        for r in results:
            status = "PASS" if r.passed else "FAIL"
            print(f"[{status}] {r.name}: {r.details}")
            if not r.passed:
                all_ok = False
        return 0 if all_ok else 1

    if args.command == "mcp":
        FulcrumMcpServer(reg).serve_stdio()
        return 0

    if args.command == "generate":
        if args.template == "fastapi":
            out = CodeScaffolder.fastapi_project(Path(args.path))
        elif args.template == "threejs":
            out = CodeScaffolder.threejs_game_project(Path(args.path))
        elif args.template == "rust":
            out = CodeScaffolder.rust_cli_project(Path(args.path))
        else:
            out = CodeScaffolder.go_service_project(Path(args.path))
        print(f"Generated {args.template} project at {out}")
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
