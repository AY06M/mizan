"""Tests de l'encodage de la sortie CLI."""

import io

from mizan import cli
from mizan.checks import ECHEC, CheckResult
from mizan.extract import Figures
from mizan.locate import StatementPages
from mizan.pipeline import ReportResult


class ReconfigurableStream(io.StringIO):
    def __init__(self):
        super().__init__()
        self.reconfigured = None

    def reconfigure(self, *, encoding, errors):
        self.reconfigured = (encoding, errors)


def test_main_reconfigures_streams_and_prints_accents(tmp_path, monkeypatch):
    (tmp_path / "rapport.pdf").touch()
    stdout = ReconfigurableStream()
    stderr = ReconfigurableStream()
    monkeypatch.setattr(cli.sys, "stdout", stdout)
    monkeypatch.setattr(cli.sys, "stderr", stderr)
    monkeypatch.setattr(
        cli,
        "analyse_report",
        lambda path, **options: ReportResult(
            file="rapport.pdf",
            societe="Société",
            annee=2025,
            nb_pages=1,
            methode="pypdfium2",
            pages=StatementPages(),
            figures=Figures(),
            checks=[CheckResult("résultat", ECHEC, "continuité")],
        ),
    )

    assert cli.main(["analyse", str(tmp_path), "--reperage", "regles"]) == 0

    assert stdout.reconfigured == ("utf-8", "replace")
    assert stderr.reconfigured == ("utf-8", "replace")
    output = stdout.getvalue()
    assert "résultat" in output
    assert "ÉCHEC" in output
    assert "continuité" in output
    assert "\ufffd" not in output
