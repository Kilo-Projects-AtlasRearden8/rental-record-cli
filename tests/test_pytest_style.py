from rental_cli.cli import main


def test_main_add_message(capsys, tmp_path, monkeypatch):
    monkeypatch.setenv("RENTAL_CLI_DATA_DIR", str(tmp_path))
    code = main(["add-message", "--landlord", "L", "--text", "t"])
    assert code == 0
    out = capsys.readouterr().out
    assert "Added entry id 1" in out


def test_main_validation_error(capsys, tmp_path, monkeypatch):
    monkeypatch.setenv("RENTAL_CLI_DATA_DIR", str(tmp_path))
    code = main(["add-payment", "--amount", "abc"])
    assert code == 1
    err = capsys.readouterr().err
    assert "error" in err.lower()
