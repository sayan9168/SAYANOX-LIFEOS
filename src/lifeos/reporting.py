"""Dataset quality checks and self-contained HTML research report export."""
from __future__ import annotations

import html
import json
from pathlib import Path

import numpy as np

from lifeos.data import load_numeric_csv


def assess_dataset(path: str | Path) -> dict:
    """Summarize numeric CSV completeness, variation, and basic time ordering."""
    source = Path(path)
    columns = load_numeric_csv(source)
    names = list(columns)
    lengths = {int(values.size) for values in columns.values()}
    if len(lengths) != 1:
        raise ValueError("dataset columns must have equal lengths")
    rows = lengths.pop()
    details = {}
    for name, values in columns.items():
        details[name] = {
            "minimum": float(np.min(values)),
            "maximum": float(np.max(values)),
            "mean": float(np.mean(values)),
            "standard_deviation": float(np.std(values)),
            "unique_values": int(np.unique(values).size),
            "constant": bool(np.all(values == values[0])),
            "finite_values": int(np.isfinite(values).sum()),
        }
    duplicate_rows = int(rows - np.unique(np.column_stack([columns[n] for n in names]), axis=0).shape[0])
    time_order = None
    if "time" in columns:
        differences = np.diff(columns["time"])
        time_order = {
            "strictly_increasing": bool(np.all(differences > 0)),
            "uniformly_sampled": bool(differences.size > 0 and np.allclose(differences, differences[0])),
            "minimum_step": float(np.min(differences)) if differences.size else None,
            "maximum_step": float(np.max(differences)) if differences.size else None,
        }
    warnings = []
    if duplicate_rows:
        warnings.append("Duplicate complete rows were detected.")
    for name, stats in details.items():
        if stats["constant"]:
            warnings.append(f"Column {name!r} is constant and may not be informative.")
    if time_order and not time_order["strictly_increasing"]:
        warnings.append("The time column is not strictly increasing.")
    return {
        "report": "lifeos-dataset-quality-v0.9",
        "source_name": source.name,
        "rows": rows,
        "columns": names,
        "duplicate_complete_rows": duplicate_rows,
        "column_statistics": details,
        "time_diagnostics": time_order,
        "warnings": warnings,
        "limitations": [
            "This is a structural numeric-data audit, not a domain-validity assessment.",
            "No missing or non-finite values can pass the strict CSV loader; malformed input is rejected.",
            "Constant-column and duplicate-row warnings require domain-specific interpretation.",
        ],
    }


def export_html_report(report_path: str | Path, output_path: str | Path) -> Path:
    """Render JSON report data as escaped, dependency-free HTML."""
    source = Path(report_path)
    payload = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("report must contain a JSON object")
    rendered = html.escape(json.dumps(payload, indent=2, ensure_ascii=False))
    title = html.escape(str(payload.get("report", payload.get("system", "LIFEOS Research Report"))))
    document = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><style>
:root{{color-scheme:light dark;font-family:system-ui,sans-serif}}body{{max-width:1000px;margin:2rem auto;padding:0 1rem;line-height:1.5}}
header{{border-bottom:1px solid #8886;margin-bottom:1rem}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;padding:1rem;border:1px solid #8886;border-radius:10px}}
small{{opacity:.7}}
</style></head><body><header><h1>SAYANOX LIFEOS</h1><p>{title}</p><small>Generated from a JSON report. Values are shown as recorded; interpretation remains the researcher's responsibility.</small></header><pre>{rendered}</pre></body></html>"""
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(document, encoding="utf-8")
    return destination
