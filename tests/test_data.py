import pytest
from lifeos.data import load_numeric_csv


def test_csv_load(tmp_path):
    p = tmp_path/"data.csv"
    p.write_text("time,value\n0,2\n1,3\n", encoding="utf-8")
    assert load_numeric_csv(p)["value"].tolist() == [2., 3.]


def test_rejects_text(tmp_path):
    p = tmp_path/"bad.csv"
    p.write_text("x\nnope\n", encoding="utf-8")
    with pytest.raises(ValueError):
        load_numeric_csv(p)
