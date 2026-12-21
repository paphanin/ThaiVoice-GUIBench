"""Release integrity checks: reject accidental private/cache inclusions and damage."""

import hashlib
from pathlib import Path
import json
import zipfile

import pytest

from scripts.package_reproducibility import (
    DOC_FILES, VERSION, build_release, jsonl_records, release_files, verify_release, write_member,
)


def test_release_metadata_follows_requested_version(tmp_path: Path) -> None:
    for relative in DOC_FILES:
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("test", encoding="utf-8")
    output = tmp_path / "release.zip"
    build_release(tmp_path, output, version="v2.0.0")
    with zipfile.ZipFile(output) as archive:
        meta = json.loads(archive.read("ThaiVoice-GUIBench-v2.0.0/RELEASE.json"))
        assert meta["version"] == "v2.0.0"
        assert meta["public_release_url"].endswith("/tag/v2.0.0")


def test_citation_and_release_agree() -> None:
    import yaml

    root = Path(__file__).resolve().parents[1]
    citation = yaml.safe_load((root / "CITATION.cff").read_text(encoding="utf-8"))
    assert citation["type"] == "dataset"
    assert f"v{citation['version']}" == VERSION
    assert citation["url"].endswith(f"/tag/{VERSION}")
    assert {"LICENSE", "LICENSE-MIT", "CITATION.cff", "DATASET_CARD.md"} <= set(DOC_FILES)


def test_submission_pdf_matches_documented_digest() -> None:
    root = Path(__file__).resolve().parents[1]
    digest = hashlib.sha256((root / "paper/main.pdf").read_bytes()).hexdigest()
    guide = (root / "docs/REPRODUCIBILITY.md").read_text(encoding="utf-8")
    assert f"`{digest}`" in guide, "Check the submission PDF before publishing a new digest"


def test_jsonl_preserves_unicode_separators_inside_transcripts() -> None:
    records = [{"transcript": "one\u2028two\u0085three"}, {"transcript": "next"}]
    payload = "\n".join(json.dumps(row, ensure_ascii=False) for row in records).encode("utf-8")
    assert jsonl_records(payload) == records


def test_file_selection_excludes_archives_caches_and_smoke(tmp_path: Path) -> None:
    for relative in DOC_FILES:
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("test", encoding="utf-8")
    for relative in ("data/audio/wav/valid.wav", "data/audio/cache/private.json", "data/archive/old.jsonl", "data/predictions/g2_smoke.jsonl", "scripts/__pycache__/old.py", ".env"):
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"test")
    selected = {path.relative_to(tmp_path).as_posix() for path in release_files(tmp_path)}
    assert "data/audio/wav/valid.wav" in selected
    assert not selected.intersection({"data/audio/cache/private.json", "data/archive/old.jsonl", "data/predictions/g2_smoke.jsonl", "scripts/__pycache__/old.py", ".env"})


def test_archive_rejects_unsafe_member(tmp_path: Path) -> None:
    path = tmp_path / "unsafe.zip"
    with zipfile.ZipFile(path, "w") as archive:
        write_member(archive, "release/../outside.txt", b"outside")
    with pytest.raises(ValueError, match="unsafe"):
        verify_release(path)


def test_archive_rejects_changed_payload(tmp_path: Path) -> None:
    path = tmp_path / "damaged.zip"
    with zipfile.ZipFile(path, "w") as archive:
        write_member(archive, "release/item.txt", b"changed")
        write_member(archive, "release/SHA256SUMS", ("0" * 64 + "  item.txt\n").encode())
    with pytest.raises(ValueError, match="checksum mismatch"):
        verify_release(path)
