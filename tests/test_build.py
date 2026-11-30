import datetime
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build  # noqa: E402

SEG = datetime.date(2026, 11, 23)


def test_situacao_ordem():
    assert build.situacao("todo", [], SEG, "aguardando_terceiro") == "aguardando_terceiro"
    assert build.situacao("prog", ["semana 2026-11-16"], SEG) == "em_execucao"
    # compromisso que passou e não foi renovado: atrasada
    assert build.situacao("todo", ["alinhamento 2026-11-16"], SEG) == "atrasada"
    # renovado para a semana: priorizada (vale a tag mais recente)
    assert build.situacao("todo", ["alinhamento 2026-11-16", "semana 2026-11-23"], SEG) == "priorizada"
    assert build.situacao("todo", ["foco 2026-11-30"], SEG) == "priorizada"
    assert build.situacao("todo", ["squad 2", "dependência"], SEG) == "planejada"


def test_compromissos():
    estados = {"1": "Done", "2": "To Do", "3": "Done"}
    c = build.compromissos([{"titulo": "a", "ids": [1, 3]}, {"titulo": "b", "ids": [1, 2]},
                            {"titulo": "c", "ids": [9]}], estados)
    assert [x["cumprida"] for x in c] == [True, False, False]
    assert c[2]["sem_dado"]


def _exec(tmp_path, monkeypatch, d):
    monkeypatch.setattr(build, "RELATORIOS_DIR", tmp_path)
    (tmp_path / "2026-11-27.json").write_text(json.dumps(d), encoding="utf-8")
    return build.ler_exec("2026-11-27")


RASTRO = {"responsavel": "Fabio", "alimentacao": ["CSV"], "sistema": "semana v2", "revisao": "Fabio, 30/11"}


def test_ler_exec_valido(tmp_path, monkeypatch):
    d = _exec(tmp_path, monkeypatch, {"rastro": RASTRO, "situacoes": {"1": {"situacao": "risco", "fonte": "x"}}})
    assert d["rastro"]["responsavel"] == "Fabio"


@pytest.mark.parametrize("d", [
    {"rastro": RASTRO, "situacoes": {"1": {"situacao": "atrasada", "fonte": "x"}}},  # atrasada é regra, não IA
    {"rastro": RASTRO, "situacoes": {"1": {"situacao": "risco"}}},                   # sem fonte
    {"rastro": {**RASTRO, "revisao": ""}},                                          # sem revisão humana
    {"rastro": RASTRO, "prioridades": [{}, {}, {}, {}]},
])
def test_ler_exec_recusa(tmp_path, monkeypatch, d):
    with pytest.raises(SystemExit):
        _exec(tmp_path, monkeypatch, d)
