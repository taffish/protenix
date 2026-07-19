#!/usr/bin/env python3
"""Guard Protenix inference against accidental model downloads."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


UPSTREAM = "/usr/local/libexec/protenix-upstream"
DEFAULT_MODEL = "protenix_base_default_v1.0.0"
TRUE_VALUES = {"1", "true", "yes", "on"}


def option_value(args: list[str], names: set[str], default: str) -> str:
    for index, arg in enumerate(args):
        if arg in names and index + 1 < len(args):
            return args[index + 1]
        for name in names:
            if arg.startswith(f"{name}="):
                return arg.split("=", 1)[1]
    return default


def is_true(value: str) -> bool:
    return value.strip().lower() in TRUE_VALUES


def check_prediction_assets(args: list[str]) -> None:
    model = option_value(args, {"-n", "--model_name"}, DEFAULT_MODEL)
    data_root = Path(os.environ.get("PROTENIX_ROOT_DIR", "/opt/protenix-data"))
    command = [
        "/usr/local/bin/protenix-check-assets",
        "--data-root",
        str(data_root),
        "--model",
        model,
    ]
    result = subprocess.run(command, check=False)
    if result.returncode == 0:
        return

    if is_true(os.environ.get("TAFFISH_PROTENIX_ALLOW_DOWNLOAD", "0")):
        print(
            "protenix: warning: required assets are incomplete; upstream "
            "automatic downloads are explicitly enabled.",
            file=sys.stderr,
        )
        return

    print(
        "protenix: refusing an implicit network download during prediction.\n"
        "Prepare and mount a complete cache with protenix-download-assets, "
        "or explicitly set TAFFISH_PROTENIX_ALLOW_DOWNLOAD=1.",
        file=sys.stderr,
    )
    raise SystemExit(66)


def main() -> None:
    args = sys.argv[1:]
    command = args[0] if args and not args[0].startswith("-") else ""

    if command in {"pred", "predict"} and not any(
        arg in {"-h", "--help"} for arg in args[1:]
    ):
        check_prediction_assets(args[1:])
        use_msa = option_value(args[1:], {"--use_msa"}, "true")
        if is_true(use_msa):
            print(
                "protenix: note: --use_msa defaults to true; inputs without "
                "precomputed MSA paths use the configured remote MSA service. "
                "Use --use_msa false for a strictly offline no-MSA run.",
                file=sys.stderr,
            )
    elif command in {"msa", "mt", "msatemplate", "prep", "inputprep"}:
        print(
            "protenix: note: protein MSA preprocessing uses a remote service; "
            "template and RNA searches also require local search databases.",
            file=sys.stderr,
        )

    os.execv(UPSTREAM, [UPSTREAM, *args])


if __name__ == "__main__":
    main()
