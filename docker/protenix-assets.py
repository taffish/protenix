#!/usr/bin/env python3
"""Download and validate external Protenix inference assets."""

from __future__ import annotations

import argparse
import hashlib
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


BASE_URL = "https://protenix.tos-cn-beijing.volces.com"
DEFAULT_MODEL = "protenix_base_default_v1.0.0"


@dataclass(frozen=True)
class Asset:
    relative_path: str
    url: str
    size: int | None
    sha256: str | None = None


COMMON_ASSETS = (
    Asset(
        "common/components.cif",
        f"{BASE_URL}/common/components.cif",
        490777362,
        "bb31ae5cf6c8bc669924313077cb4231ee5ffefd3a20118cd14f3ec89f8bb6a5",
    ),
    Asset(
        "common/components.cif.rdkit_mol.pkl",
        f"{BASE_URL}/common/components.cif.rdkit_mol.pkl",
        142498117,
        "d1cfb71f5993a3ebea7c47877022d7f597bbfbaf86e28a4770e957da6c50cd35",
    ),
    Asset(
        "common/clusters-by-entity-40.txt",
        f"{BASE_URL}/common/clusters-by-entity-40.txt",
        21699572,
        "1ab4af905e75b382eda8dec59917dc3608bee0729e36b9e71baf860bbe86850c",
    ),
    Asset(
        "common/obsolete_release_date.csv",
        f"{BASE_URL}/common/obsolete_release_date.csv",
        134716,
        "a4f3f63ac5d7eebd78b07995cc669b9eccd6f5d8813c9492c9df02868893cf33",
    ),
    Asset(
        "common/obsolete_to_successor.json",
        f"{BASE_URL}/common/obsolete_to_successor.json",
        86882,
        "2bc08348d0efba438c109bb27be6fa25b611d371c60b8a8da3de387a4a0698ad",
    ),
    Asset(
        "common/release_date_cache.json",
        f"{BASE_URL}/common/release_date_cache.json",
        12754898,
        "8b1ef12ddc01a0d5eb2d388c77ded91aa906eebce7440726c57b6f8d1a3ec142",
    ),
)


MODEL_SIZES = {
    "protenix-v2": None,
    "protenix_base_default_v1.0.0": 1475950125,
    "protenix_base_20250630_v1.0.0": 1475945945,
    "protenix_base_default_v0.5.0": 1474265486,
    "protenix_base_constraint_v0.5.0": 1475206741,
    "protenix_mini_default_v0.5.0": 537049294,
    "protenix_tiny_default_v0.5.0": 443171586,
    "protenix_mini_esm_v0.5.0": 541640990,
    "protenix_mini_ism_v0.5.0": 541640990,
}


MODEL_SHA256 = {
    "protenix_base_default_v1.0.0": (
        "2b7d5a8b30494514fc47fd2271a16260528cdba170ba09cc112fdecd8f85ec04"
    ),
}


EXTRA_MODEL_ASSETS = {
    "protenix_mini_esm_v0.5.0": (
        ("esm2_t36_3B_UR50D", 5678116398),
        ("esm2_t36_3B_UR50D-contact-regression", 6759),
    ),
    "protenix_mini_ism_v0.5.0": (
        ("esm2_t36_3B_UR50D_ism", 11356246722),
        ("esm2_t36_3B_UR50D_ism-contact-regression", 7582),
    ),
}


SEARCH_DATABASE = Asset(
    ".downloads/search_database.tar.gz",
    f"{BASE_URL}/search_database.tar.gz",
    30675002513,
)


SEARCH_DATABASE_FILES = (
    "search_database/pdb_seqres_2022_09_28.fasta",
    "search_database/nt_rna_2023_02_23_clust_seq_id_90_cov_80_rep_seq.fasta",
    "search_database/rfam_14_9_clust_seq_id_90_cov_80_rep_seq.fasta",
    "search_database/rnacentral_active_seq_id_90_cov_80_linclust.fasta",
)


def model_assets(model: str) -> tuple[Asset, ...]:
    if model not in MODEL_SIZES:
        supported = ", ".join(sorted(MODEL_SIZES))
        raise SystemExit(f"unsupported model {model!r}; choose one of: {supported}")

    assets = [
        Asset(
            f"checkpoint/{model}.pt",
            f"{BASE_URL}/checkpoint/{model}.pt",
            MODEL_SIZES[model],
            MODEL_SHA256.get(model),
        )
    ]
    for name, size in EXTRA_MODEL_ASSETS.get(model, ()):
        assets.append(
            Asset(
                f"checkpoint/{name}.pt",
                f"{BASE_URL}/checkpoint/{name}.pt",
                size,
            )
        )
    return tuple(assets)


def sha256sum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_file(path: Path, asset: Asset, checksum: bool = True) -> list[str]:
    problems: list[str] = []
    if not path.is_file():
        return [f"missing: {path}"]
    if asset.size is not None and path.stat().st_size != asset.size:
        problems.append(
            f"size mismatch: {path} (got {path.stat().st_size}, expected {asset.size})"
        )
    if checksum and asset.sha256 and sha256sum(path) != asset.sha256:
        problems.append(f"SHA256 mismatch: {path}")
    if asset.size is None and path.stat().st_size == 0:
        problems.append(f"empty: {path}")
    return problems


def print_asset(asset: Asset, data_root: Path) -> None:
    size = str(asset.size) if asset.size is not None else "not published"
    checksum = asset.sha256 or "size validation only"
    print(f"path:   {data_root / asset.relative_path}")
    print(f"url:    {asset.url}")
    print(f"bytes:  {size}")
    print(f"verify: {checksum}")


def download_asset(asset: Asset, data_root: Path, force: bool, dry_run: bool) -> None:
    destination = data_root / asset.relative_path
    if dry_run:
        print_asset(asset, data_root)
        return

    existing_problems = verify_file(destination, asset)
    if destination.exists() and not existing_problems:
        print(f"ok: {destination}")
        return
    if destination.exists() and not force:
        raise SystemExit("\n".join(existing_problems + ["rerun with --force to replace it"]))

    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(f"{destination.name}.part")
    if force:
        destination.unlink(missing_ok=True)
        partial.unlink(missing_ok=True)
    print(f"download: {asset.url}")
    subprocess.run(
        [
            "curl",
            "-fL",
            "--retry",
            "8",
            "--retry-delay",
            "5",
            "--connect-timeout",
            "30",
            "-C",
            "-",
            "-o",
            str(partial),
            asset.url,
        ],
        check=True,
    )
    problems = verify_file(partial, asset)
    if problems:
        raise SystemExit("\n".join(problems))
    os.replace(partial, destination)
    print(f"ready: {destination}")


def selected_models(args: argparse.Namespace) -> list[str]:
    if args.no_model:
        return []
    return args.model or [DEFAULT_MODEL]


def download_command(args: argparse.Namespace) -> int:
    data_root = Path(args.data_root).expanduser().resolve()
    data_root.mkdir(parents=True, exist_ok=True)
    if not args.skip_common:
        for asset in COMMON_ASSETS:
            download_asset(asset, data_root, args.force, args.dry_run)
    for model in selected_models(args):
        for asset in model_assets(model):
            download_asset(asset, data_root, args.force, args.dry_run)
    if args.search_database:
        database_ready = all(
            (data_root / relative_path).is_file()
            and (data_root / relative_path).stat().st_size > 0
            for relative_path in SEARCH_DATABASE_FILES
        )
        if database_ready and not args.force:
            print(f"ok: {data_root / 'search_database'}")
            return 0
        download_asset(SEARCH_DATABASE, data_root, args.force, args.dry_run)
        if not args.dry_run:
            archive = data_root / SEARCH_DATABASE.relative_path
            print(f"extract: {archive}")
            subprocess.run(["tar", "-xzf", str(archive), "-C", str(data_root)], check=True)
            if not args.keep_archive:
                archive.unlink()
            missing = [
                str(data_root / relative_path)
                for relative_path in SEARCH_DATABASE_FILES
                if not (data_root / relative_path).is_file()
            ]
            if missing:
                raise SystemExit("search database extraction is incomplete:\n" + "\n".join(missing))
    return 0


def check_command(args: argparse.Namespace) -> int:
    data_root = Path(args.data_root).expanduser().resolve()
    problems: list[str] = []
    if not args.skip_common:
        for asset in COMMON_ASSETS:
            problems.extend(verify_file(data_root / asset.relative_path, asset, not args.quick))
    for model in selected_models(args):
        for asset in model_assets(model):
            problems.extend(verify_file(data_root / asset.relative_path, asset, not args.quick))
    if args.search_database:
        for relative_path in SEARCH_DATABASE_FILES:
            path = data_root / relative_path
            if not path.is_file() or path.stat().st_size == 0:
                problems.append(f"missing or empty: {path}")
    if problems:
        print("Protenix asset cache is incomplete:", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        print("Run protenix-download-assets in the target cache directory.", file=sys.stderr)
        return 1

    if args.load_checkpoint:
        for model in selected_models(args):
            checkpoint = data_root / f"checkpoint/{model}.pt"
            subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import sys, torch; obj=torch.load(sys.argv[1], map_location='cpu', weights_only=False); print(type(obj).__name__)",
                    str(checkpoint),
                ],
                check=True,
            )
    print(f"Protenix asset cache is ready: {data_root}")
    return 0


def add_shared_options(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--model", action="append", metavar="NAME")
    parser.add_argument("--no-model", action="store_true")
    parser.add_argument("--skip-common", action="store_true")
    parser.add_argument("--search-database", action="store_true")
    parser.add_argument("--list-models", action="store_true")


def parse_args() -> tuple[str, argparse.Namespace]:
    invoked = Path(sys.argv[0]).name
    if "download" in invoked:
        mode = "download"
        parser = argparse.ArgumentParser(
            prog=invoked,
            description="Download Protenix model and common assets.",
        )
        add_shared_options(parser)
        parser.set_defaults(data_root=os.getcwd())
        parser.add_argument("--force", action="store_true")
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--keep-archive", action="store_true")
    else:
        mode = "check"
        parser = argparse.ArgumentParser(
            prog=invoked,
            description="Validate a Protenix asset cache.",
        )
        add_shared_options(parser)
        parser.set_defaults(data_root=os.environ.get("PROTENIX_ROOT_DIR", os.getcwd()))
        parser.add_argument("--quick", action="store_true", help="Skip SHA256 checks.")
        parser.add_argument("--load-checkpoint", action="store_true")
    args = parser.parse_args()
    if args.list_models:
        for model in sorted(MODEL_SIZES):
            marker = " (default)" if model == DEFAULT_MODEL else ""
            print(f"{model}{marker}")
        raise SystemExit(0)
    return mode, args


def main() -> int:
    mode, args = parse_args()
    return download_command(args) if mode == "download" else check_command(args)


if __name__ == "__main__":
    raise SystemExit(main())
