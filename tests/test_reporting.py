import json

import pytest

from lifeos.reporting import assess_dataset, export_html_report


def test_assess_dataset_reports_constant_columns_and_time_order(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("time,signal,constant\n0,1,4\n1,2,4\n2,3,4\n", encoding="utf-8")
    result = assess_dataset(path)
    assert result["rows"] == 3
    assert result["column_statistics"]["constant"]["constant"] is True
    assert result["time_diagnostics"]["strictly_increasing"] is True
    assert any("constant" in warning for warning in result["warnings"])


def test_assess_dataset_rejects_non_numeric_and_nonfinite(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("x\n1\nNaN\n", encoding="utf-8")
    with pytest.raises(ValueError):
        assess_dataset(path)


def test_html_report_escapes_untrusted_report_text(tmp_path):
    source = tmp_path / "report.json"
    output = tmp_path / "report.html"
    source.write_text(json.dumps({"report": "<script>alert(1)</script>", "value": 3}), encoding="utf-8")
    export_html_report(source, output)
    rendered = output.read_text(encoding="utf-8")
    assert "&lt;script&gt;" in rendered
    assert "<script>alert(1)</script>" not in rendered


def test_html_report_requires_json_object(tmp_path):
    source = tmp_path / "report.json"
    source.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError):
        export_html_report(source, tmp_path / "out.html")
