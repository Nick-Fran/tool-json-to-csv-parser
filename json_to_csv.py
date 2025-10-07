#!/usr/bin/env python3
"""
json_to_csv.py

Usage:
    python json_to_csv.py input.json output.csv

Description:
    Generic JSON -> CSV converter.
    - Accepts a JSON array of objects, or a JSON object containing an array.
    - Flattens nested dictionaries using dot notation (e.g. "a.b.c").
    - Represents lists of primitives as joined strings ("v1|v2|v3").
    - Represents lists of objects as JSON-encoded strings.
"""

import sys
import json
import csv
import argparse
from typing import Any, Dict, List, Tuple

def flatten(obj: Any, parent_key: str = "", sep: str = ".") -> Dict[str, Any]:
    """
    Flatten a nested dict into a flat dict with dot-separated keys.
    Non-dict values are returned as-is. Lists are handled specially:
      - list of primitives -> joined with '|'
      - list containing dicts -> JSON string of the list
    """
    items: List[Tuple[str, Any]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            items.extend(flatten(v, new_key, sep=sep).items())
    elif isinstance(obj, list):
        # Decide how to represent list
        if all(not isinstance(x, (dict, list)) for x in obj):
            # primitives -> join as pipe-separated string
            items.append((parent_key, "|".join("" if x is None else str(x) for x in obj)))
        else:
            # contains nested structures -> JSON-encode entire list
            items.append((parent_key, json.dumps(obj, ensure_ascii=False)))
    else:
        items.append((parent_key, obj))
    return dict(items)

def normalize_json_input(data: Any) -> List[Dict[str, Any]]:
    """
    Convert loaded JSON into a list of dicts/records.
    If data is a list -> assume it's the records.
    If data is a dict -> try to find the first list value; otherwise treat it as single record.
    """
    if isinstance(data, list):
        # list may contain primitives or dicts; we expect dicts
        return [x if isinstance(x, dict) else {"value": x} for x in data]
    elif isinstance(data, dict):
        # if any value is a list of dicts, choose the first such list
        for v in data.values():
            if isinstance(v, list):
                return [x if isinstance(x, dict) else {"value": x} for x in v]
        # otherwise treat the dict itself as a single record
        return [data]
    else:
        # primitive -> single record with "value"
        return [{"value": data}]

def collect_headers(records: List[Dict[str, Any]]) -> List[str]:
    headers = set()
    for rec in records:
        headers.update(rec.keys())
    # keep deterministic order: sort alphabetically
    return sorted(headers)

def main(argv=None):
    parser = argparse.ArgumentParser(description="Generic JSON to CSV converter.")
    parser.add_argument("input", help="Input JSON file (e.g. input.json)")
    parser.add_argument("output", nargs="?", default="output.csv", help="Output CSV file (default: output.csv)")
    args = parser.parse_args(argv)

    with open(args.input, "r", encoding="utf-8") as f:
        raw = json.load(f)

    normalized = normalize_json_input(raw)

    # Flatten each record
    flat_records: List[Dict[str, Any]] = []
    for rec in normalized:
        flat = flatten(rec)
        # Ensure all keys are strings and values are basic types
        cleaned = {}
        for k, v in flat.items():
            # If v is dict -> JSON encode
            if isinstance(v, (dict, list)):
                cleaned[k] = json.dumps(v, ensure_ascii=False)
            elif v is None:
                cleaned[k] = ""
            else:
                cleaned[k] = str(v)
        flat_records.append(cleaned)

    headers = collect_headers(flat_records)

    # Write CSV
    with open(args.output, "w", encoding="utf-8", newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=headers, extrasaction='ignore', quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        for rec in flat_records:
            # ensure all headers present
            row = {h: rec.get(h, "") for h in headers}
            writer.writerow(row)

    print(f"Wrote {len(flat_records)} rows to {args.output}")

if __name__ == "__main__":
    main()
