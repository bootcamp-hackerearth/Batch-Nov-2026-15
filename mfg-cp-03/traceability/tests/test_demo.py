from traceability.demo import run_demo


def test_demo_runs_end_to_end_and_reports_expected_recall(capsys):
    result = run_demo()
    out = capsys.readouterr().out
    assert "RECALL SCOPE" in out
    assert result["recall"]["customers"] == ["CUST-A", "CUST-B"]
    assert result["recall"]["serials_in_stock"] == [result["unshipped_serial"]]
