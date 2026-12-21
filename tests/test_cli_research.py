import csv
import json
from lifeos.cli import main


def test_cli_compete_compare_and_bundle(tmp_path, monkeypatch):
    source=tmp_path/"data.csv"
    with source.open("w",newline="") as stream:
        writer=csv.writer(stream); writer.writerow(["time","prey","predator"])
        for i in range(30): writer.writerow([i,1+i*.1,2+i*.05])
    def run(argv):
        monkeypatch.setattr("sys.argv",["lifeos",*argv]); main()
    hypothesis=tmp_path/"hypothesis.json"
    run(["hypothesis","--input",str(source),"--target","prey","--output",str(hypothesis)])
    assert json.loads(hypothesis.read_text())["status"]=="unvalidated_proposal"
    competition=tmp_path/"compete.json"
    run(["compete","--input",str(source),"--target","prey","--output",str(competition)])
    assert json.loads(competition.read_text())["report"]=="lifeos-model-competition-v1"
    first=tmp_path/"a.json"; second=tmp_path/"b.json"
    first.write_text('{"metrics":{"rmse":2},"configuration":{"seed":1}}')
    second.write_text('{"metrics":{"rmse":1},"configuration":{"seed":1}}')
    compared=tmp_path/"compared.json"
    run(["compare-reports","--first",str(first),"--second",str(second),"--output",str(compared)])
    assert json.loads(compared.read_text())["metrics"]["rmse"]["difference_second_minus_first"]==-1
    config=tmp_path/"config.json"; config.write_text('{"seed":1}')
    bundle=tmp_path/"bundle.zip"
    run(["bundle","--report",str(first),"--configuration",str(config),"--output",str(bundle)])
    validation=tmp_path/"validation.json"
    run(["validate-bundle","--input",str(bundle),"--output",str(validation)])
    assert json.loads(validation.read_text())["valid"] is True
