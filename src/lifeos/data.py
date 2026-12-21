"""Validation-first numeric CSV loading."""
from __future__ import annotations
import csv
from pathlib import Path
import numpy as np


def load_numeric_csv(path: str | Path) -> dict[str, np.ndarray]:
    """Load a headered CSV; reject empty, duplicate, non-numeric, or non-finite data."""
    with Path(path).open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames
        if not headers or len(set(headers)) != len(headers):
            raise ValueError("CSV must have unique column headers")
        rows = list(reader)
    if not rows:
        raise ValueError("CSV contains no data rows")
    output = {}
    for name in headers:
        try:
            values = np.asarray([float(row[name]) for row in rows], dtype=float)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"column {name!r} must be numeric") from exc
        if not np.all(np.isfinite(values)):
            raise ValueError(f"column {name!r} contains non-finite values")
        output[name] = values
    return output
