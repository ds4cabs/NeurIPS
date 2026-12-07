#!/usr/bin/env python3
"""Build the curated NeurIPS 2026 paper dataset from Jueun Kim's explorer."""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
from pathlib import Path

SOURCE_COMMIT = "f37ff039ae1993a84f72539bd8689b7afdba7ee0"
RAW_ROOT = f"https://raw.githubusercontent.com/juevn/neurips2026/{SOURCE_COMMIT}"
BIOMEDICAL_TITLE_IDS = {
    "138889", "138950", "138960", "138971", "139021", "139071", "139097",
    "139102", "139162", "139232", "139463", "139548", "139551",
    "139595", "139604", "139620", "139625", "139679", "139689", "139715",
    "139788", "139799", "140081", "148223", "148298", "148509", "148619",
    "148943", "149065", "149098", "149120", "149127", "149130", "149149",
    "149401",
    "149597", "149608", "149616", "149637", "150016", "150249", "150453",
    "150688", "150996", "151169", "151383", "151677", "151758", "151783",
    "151967", "152355", "152585", "152822", "152826", "152927", "152953",
    "153258", "153354", "153396", "153453", "153565", "153871", "153945",
    "154029",
    "154133", "154523", "154632", "154851", "155085", "155436", "155859",
    "155344", "155923",
}
AI4SCI_AREA_INDEX = 14


def display_title(title: str) -> str:
    """Convert the small LaTeX subset used in titles into readable plain text."""
    text = title.replace(r"\mbox{-}", "-")
    replacements = {
        r"\pm": "±",
        r"\Delta": "Δ",
        r"\times": "×",
        r"\rightarrow": "→",
    }
    for source, replacement in replacements.items():
        text = text.replace(source, replacement)
    for _ in range(3):
        text = re.sub(r"\\(?:mathrm|texttt|textit|mathbf|mathit|mbox)\{([^{}]*)\}", r"\1", text)
    text = text.replace("$", "").replace("{", "").replace("}", "")
    text = text.replace(r"\\", " ")
    return re.sub(r"\s+", " ", text).strip()


def parse_js_assignment(text: str, prefix: str) -> dict:
    payload = text.split(prefix, 1)[1].rsplit(";", 1)[0]
    return json.loads(payload)


def read_source(filename: str, source_dir: Path | None) -> str:
    if source_dir:
        return (source_dir / filename).read_text(encoding="utf-8")
    with urllib.request.urlopen(f"{RAW_ROOT}/{filename}", timeout=60) as response:
        return response.read().decode("utf-8")


def build_records(source_dir: Path | None = None) -> list[dict]:
    papers = parse_js_assignment(read_source("papers.js", source_dir), "window.PAPERS=")
    explorer = parse_js_assignment(read_source("data.js", source_dir), "window.NEURIPS=")
    institutions = [item["n"] for item in explorer["inst"]]
    areas = explorer["meta"]["areas"]
    sessions = papers["sessions"]

    records = []
    for row in papers["rows"]:
        title, institution_ids, area_index, path, session_index = row[:5]
        paper_id = path.rsplit("/", 1)[-1]
        is_ai4sci = area_index == AI4SCI_AREA_INDEX
        is_biomedical_title = paper_id in BIOMEDICAL_TITLE_IDS
        if not (is_ai4sci or is_biomedical_title):
            continue

        area = areas[area_index]
        records.append(
            {
                "id": paper_id,
                "title": title,
                "display_title": display_title(title),
                "url": f"https://neurips.cc/virtual/2026/{path}",
                "presentation": path.split("/", 1)[0].title(),
                "session": sessions[session_index] if session_index < len(sessions) else "",
                "area": area["short"],
                "area_full": area["name"],
                "area_color": area["color"],
                "institutions": [institutions[index] for index in institution_ids],
                "selection_basis": (
                    "AI for Science & Neuro area" if is_ai4sci else "Biomedical title filter"
                ),
            }
        )

    records.sort(key=lambda item: item["title"].casefold())
    if len(records) != 711:
        raise RuntimeError(f"Expected 711 records, generated {len(records)}")
    if len({record["id"] for record in records}) != len(records):
        raise RuntimeError("Duplicate paper IDs detected")
    return records


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", type=Path, help="Use a local clone of juevn/neurips2026")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "papers.js",
    )
    args = parser.parse_args()

    records = build_records(args.source_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(records, ensure_ascii=False, separators=(",", ":"))
    args.output.write_text(f"window.NEURIPS_PAPERS={payload};\n", encoding="utf-8")
    print(f"Wrote {len(records)} records to {args.output}")


if __name__ == "__main__":
    main()
