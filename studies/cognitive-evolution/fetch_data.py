"""Download the three verified small source files and validate their exact bytes.

This downloads public sources to an ignored local cache. It never executes the
downloaded R script, accepts changed data silently, or redistributes participant rows.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
MAX_BYTES = 2_000_000


def validate_bytes(data: bytes, source: dict) -> None:
    if len(data) != source["bytes"]:
        raise ValueError(f"Unexpected size for {source['filename']}: {len(data)}; expected {source['bytes']}")
    if hashlib.sha256(data).hexdigest() != source["sha256"]:
        raise ValueError(f"Checksum mismatch for {source['filename']}; inspect the source version before updating")


def fetch(source: dict, destination: Path) -> dict:
    filename = source["filename"]
    if Path(filename).name != filename or urlparse(source["url"]).scheme != "https":
        raise ValueError("Manifest requires a plain filename and an HTTPS URL")
    destination.mkdir(parents=True, exist_ok=True)
    path = destination / filename
    if path.exists():
        validate_bytes(path.read_bytes(), source)
        return {"filename": filename, "status": "verified_existing", "bytes": source["bytes"],
                "sha256": source["sha256"]}
    request = Request(source["url"], headers={"User-Agent": "cognitive-evolution-reproducibility/0.2.0"})
    with urlopen(request, timeout=45) as response:
        if response.status != 200:
            raise ValueError(f"Unexpected HTTP status {response.status}")
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("Source exceeded the download limit")
    validate_bytes(raw, source)
    # Validate completely before installing any bytes under the expected filename.
    with tempfile.NamedTemporaryFile(dir=destination, delete=False) as temporary:
        temporary.write(raw)
        temporary_path = Path(temporary.name)
    try:
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)
    return {"filename": filename, "status": "downloaded_and_verified", "bytes": len(raw),
            "sha256": source["sha256"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", choices=("brain", "stress", "all"), default="all")
    args = parser.parse_args()
    manifest = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
    for source in manifest["sources"]:
        if args.dataset in (source["id"], "all"):
            print(json.dumps(fetch(source, ROOT / "data/raw"), ensure_ascii=False))


if __name__ == "__main__":
    main()
