#!/usr/bin/env python3
"""Download the five unchanged v1.0.0 image ZIPs for the v1.0.1 annotation release."""

from __future__ import annotations

import argparse
import csv
import hashlib
import re
import shutil
import stat
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath


ASSET_NAMES = {
    "images_train_part1.zip", "images_train_part2.zip", "images_train_part3.zip",
    "images_val.zip", "images_test.zip",
}
CHUNK = 1024 * 1024


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(CHUNK), b""):
            digest.update(block)
    return digest.hexdigest()


def valid_hash(value: str) -> bool:
    return re.fullmatch(r"[0-9a-f]{64}", value.lower()) is not None


def get_column(row: dict[str, str], candidates: tuple[str, ...]) -> str:
    for key in candidates:
        if row.get(key):
            return row[key].strip()
    raise ValueError(f"Manifest must include one of these columns: {candidates}")


def load_assets(path: Path) -> dict[str, tuple[int, str]]:
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            name = get_column(row, ("file_name", "filename", "asset", "asset_name", "name"))
            count = int(get_column(row, ("bytes", "size_bytes", "archive_bytes")))
            digest = get_column(row, ("sha256", "archive_sha256")).lower()
            if name not in ASSET_NAMES or name in result or count <= 0 or not valid_hash(digest):
                raise ValueError(f"Invalid or duplicate asset manifest entry: {name}")
            result[name] = (count, digest)
    if set(result) != ASSET_NAMES:
        raise ValueError("asset_manifest.csv must list all five expected image ZIPs exactly once")
    return result


def load_checksums(path: Path) -> tuple[dict[str, str], dict[str, str]]:
    images, labels = {}, {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            for field, hash_field, output, folder, suffix in (
                ("image", "image_sha256", images, "images", ".jpg"),
                ("label", "label_sha256", labels, "labels", ".txt"),
            ):
                name = row[field].strip()
                parts = PurePosixPath(name).parts
                digest = row[hash_field].strip().lower()
                if (len(parts) != 2 or parts[0] != folder or "\\" in name
                        or parts[1] in (".", "..") or ":" in name
                        or PurePosixPath(name).suffix.lower() != suffix
                        or not valid_hash(digest) or name in output):
                    raise ValueError(f"Invalid or duplicate checksum entry: {name}")
                output[name] = digest
    if len(images) != 1447 or len(labels) != 1447:
        raise ValueError("The version 1 dataset must have 1,447 images and 1,447 labels in its checksum manifest")
    return images, labels


def verify_asset(path: Path, count: int, digest: str) -> None:
    if not path.is_file() or path.stat().st_size != count:
        raise ValueError(f"Missing asset or unexpected size: {path}")
    if sha256(path) != digest:
        raise ValueError(f"Incorrect SHA-256 for {path}. Remove the failed copy and retry.")


def download_asset(repo: str, tag: str, destination: Path, count: int, digest: str) -> None:
    if destination.exists():
        verify_asset(destination, count, digest)
        print(f"Already verified: {destination.name}", flush=True)
        return
    encoded_tag = urllib.parse.quote(tag, safe="")
    encoded_name = urllib.parse.quote(destination.name, safe="")
    url = f"https://github.com/{repo}/releases/download/{encoded_tag}/{encoded_name}"
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "UAV-corrosion-dataset-downloader/1.0"})
        print(f"Downloading {destination.name} ({count / 1024**2:.1f} MiB)...", flush=True)
        with urllib.request.urlopen(request, timeout=120) as response:
            with tempfile.NamedTemporaryFile(dir=destination.parent, suffix=".part", delete=False) as out:
                temporary = Path(out.name)
                written, next_report = 0, 128 * 1024**2
                for block in iter(lambda: response.read(CHUNK), b""):
                    out.write(block)
                    written += len(block)
                    if written >= next_report:
                        print(f"  {written * 100 / count:.1f}%", flush=True)
                        next_report += 128 * 1024**2
        verify_asset(temporary, count, digest)
        if destination.exists():
            raise FileExistsError(f"Asset appeared during download: {destination}")
        temporary.rename(destination)
        print(f"Verified {destination.name}", flush=True)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def extract_images(archive: Path, root: Path, expected: dict[str, str], seen: set[str]) -> None:
    with zipfile.ZipFile(archive) as zf:
        info_list = zf.infolist()
        names = []
        for info in info_list:
            name = info.filename
            if info.is_dir() and name == "images/":
                continue
            if (info.is_dir() or name not in expected or name in seen or name in names
                    or stat.S_ISLNK(info.external_attr >> 16)):
                raise ValueError(f"Unexpected, unsafe or duplicate archive entry in {archive.name}: {name}")
            names.append(name)
        seen.update(names)
        for name in names:
            destination = root / name
            if destination.parent.resolve() != (root / "images").resolve():
                raise ValueError(f"Unsafe output location: {destination}")
            if destination.is_symlink():
                raise ValueError(f"Refusing to write through symlink: {destination}")
            if destination.exists():
                if sha256(destination) != expected[name]:
                    raise ValueError(f"Existing image differs from release: {destination}. Move it aside and retry.")
                continue
            temporary: Path | None = None
            try:
                with zf.open(name) as source, tempfile.NamedTemporaryFile(
                    dir=destination.parent, suffix=".part", delete=False
                ) as output:
                    temporary = Path(output.name)
                    shutil.copyfileobj(source, output, CHUNK)
                if destination.exists():
                    raise FileExistsError(f"Image appeared during extraction: {destination}")
                temporary.rename(destination)
            finally:
                if temporary is not None and temporary.exists():
                    temporary.unlink()
        print(f"Extracted {len(names)} images from {archive.name}", flush=True)


def verify_files(root: Path, images: dict[str, str], labels: dict[str, str]) -> None:
    for group, paths in (("images", images), ("labels", labels)):
        print(f"Checking {len(paths)} {group} against file_checksums.csv...", flush=True)
        for name, digest in paths.items():
            current = root / name
            if not current.is_file() or current.is_symlink() or sha256(current) != digest:
                raise ValueError(f"Missing or incorrect file: {name}")
    print("All 1,447 images and 1,447 label files passed SHA-256 verification.", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", help="Public GitHub repository in OWNER/REPO format")
    parser.add_argument("--tag", default="v1.0.0",
                        help="GitHub image-asset release tag (v1.0.1 annotations use v1.0.0 image ZIPs)")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent,
                        help="Dataset repository folder (default: parent of scripts/)")
    parser.add_argument("--archives-dir", type=Path,
                        help="Location for downloaded ZIPs or already-downloaded local assets")
    parser.add_argument("--local-only", action="store_true", help="Use existing ZIPs without network access")
    parser.add_argument("--verify", action="store_true", help="Also check every extracted image and label SHA-256")
    parser.add_argument("--verify-only", action="store_true", help="Check existing images and labels without downloading")
    args = parser.parse_args()
    root = args.root.resolve()
    images, labels = load_checksums(root / "file_checksums.csv")
    if args.verify_only:
        verify_files(root, images, labels)
        return

    if not args.local_only:
        valid_repo = args.repo and re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.repo)
        if not valid_repo or any(p in (".", "..") for p in args.repo.split("/")):
            parser.error("Use --repo OWNER/REPO for the published GitHub repository, or --local-only")
    assets = load_assets(root / "asset_manifest.csv")
    archives_dir = args.archives_dir.resolve() if args.archives_dir else root / ".dataset_downloads"
    images_directory = root / "images"
    if images_directory.is_symlink():
        raise ValueError("Refusing to extract images through a symlink")
    images_directory.mkdir(exist_ok=True)

    seen: set[str] = set()
    for name, (count, digest) in assets.items():
        archive = archives_dir / name
        if args.local_only:
            verify_asset(archive, count, digest)
        else:
            download_asset(args.repo, args.tag, archive, count, digest)
        extract_images(archive, root, images, seen)
    if seen != set(images):
        raise ValueError(f"Image ZIPs contain {len(seen)} of the 1,447 expected images")
    if args.verify:
        verify_files(root, images, labels)
    else:
        print("All five image archives passed SHA-256 checks and all 1,447 images were extracted.", flush=True)
        print("For individual image and label SHA-256 checks, run this script with --verify-only.", flush=True)


if __name__ == "__main__":
    main()
