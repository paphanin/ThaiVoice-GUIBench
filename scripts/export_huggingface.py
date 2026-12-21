"""Export the frozen speech trials as two Hugging Face Parquet splits, offline."""

from collections import Counter
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
from datasets import Audio, Features, Image, List, Value

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "huggingface" / "data"
STRINGS = (
    "audio_id", "utterance_id", "split", "tier", "language_class", "text_gold",
    "domain", "screen_id", "intent_id", "mapping_id", "target_element_id",
    "engine_id", "provider_voice", "audio_path", "image_path",
)
FEATURES = Features({
    "audio": Audio(sampling_rate=24000),
    "screen": Image(),
    **{name: Value("string") for name in STRINGS},
    "target_bbox": List(Value("int32"), length=4),
    "include_in_experiments": Value("bool"),
})


def records(relative):
    with (ROOT / "data" / relative).open(encoding="utf-8-sig") as source:
        return [json.loads(line) for line in source if line.strip()]


def media(relative):
    path = (ROOT / relative).resolve()
    if not path.is_relative_to(ROOT / "data"):
        raise ValueError(f"Unexpected media path {relative}")
    return {"path": path.name, "bytes": path.read_bytes()}


def trials():
    screens = {s["screen_id"]: s for s in records("screens/screens.jsonl")}
    commands = {u["utterance_id"]: u for u in records("utterances/utterances_audited.jsonl")}
    splits = {
        uid: split
        for split in ("dev", "test")
        for uid in json.loads((ROOT / f"data/splits/{split}.json").read_text("utf-8"))["utterance_ids"]
    }
    for audio in records("audio/audio_manifest.jsonl"):
        command = commands[audio["utterance_id"]]
        if audio["text"] != command["text_gold"] or audio["split"] != splits[command["utterance_id"]]:
            raise ValueError(f"Transcript or split mismatch for {audio['audio_id']}")
        screen = screens[command["screen_id"]]
        target, = (e for e in screen["elements"] if e["element_id"] == command["target_element_id"])
        fields = screen | command | audio
        yield {
            **{key: fields[key] for key in STRINGS},
            "target_bbox": target["bbox"],
            "include_in_experiments": audio["include_in_experiments"],
            "audio": media(audio["audio_path"]),
            "screen": media(screen["image_path"]),
        }


def export():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    rows = list(trials())
    if len({r["audio_id"] for r in rows}) != 480 or len({r["utterance_id"] for r in rows}) != 128:
        raise ValueError("Unexpected number of distinct recordings or commands")
    counts = Counter((r["split"], r["include_in_experiments"]) for r in rows)
    if counts != {("dev", True): 96, ("test", True): 375, ("test", False): 9}:
        raise ValueError(f"Unexpected trial counts {counts}")
    for split in ("dev", "test"):
        path = OUTPUT / f"{split}.parquet"
        expected = [r for r in rows if r["split"] == split]
        table = pa.Table.from_pylist(expected, schema=FEATURES.arrow_schema)
        pq.write_table(table, path, compression="zstd", row_group_size=32)
        actual = pq.read_table(path)
        # Parquet renames a list's internal child from "item" to "element".
        if (actual.schema != table.schema or actual.schema.metadata != table.schema.metadata
                or actual.to_pylist() != expected):
            raise ValueError(f"Parquet round trip failed for {split}")
        print(f"Verified {len(expected)} {split} rows including audio, image and annotation bytes")


if __name__ == "__main__":
    export()
