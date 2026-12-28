from .boolean_candidate_gate import (
    PesosHamiltoniano,
    RestriccionDura,
    boolean_candidate_gate,
)


def test_reposo_gana_con_h_positivo():
    pesos = PesosHamiltoniano(
        version="1.0.0",
        acciones=("verifier", "hmac_check"),
        h={"verifier": 0.4, "hmac_check": 0.4},
        J={("hmac_check", "verifier"): -0.7},
    )
    out = boolean_candidate_gate(pesos)
    assert out["status"] == "OK"
    assert out["selected"] == {"verifier": 0, "hmac_check": 0}
    assert out["E_reposo"] == 0.0
    assert out["authority"] == "none"
    assert out["may_execute"] is False


def test_sinergia_suficiente_gana():
    pesos = PesosHamiltoniano(
        version="1.0.0",
        acciones=("verifier", "hmac_check"),
        h={"verifier": 0.4, "hmac_check": 0.4},
        J={("hmac_check", "verifier"): -1.2},
    )
    out = boolean_candidate_gate(pesos, permitir_reposo=False)
    assert out["status"] == "OK"
    assert out["selected"] == {"verifier": 1, "hmac_check": 1}


def test_conflicto_penaliza():
    pesos = PesosHamiltoniano(
        version="1.0.0",
        acciones=("a", "b"),
        h={"a": 0.1, "b": 0.1},
        J={("a", "b"): 5.0},
    )
    out = boolean_candidate_gate(pesos, permitir_reposo=False)
    # a=1,b=0 y a=0,b=1 empatan.
    # Fail-closed: sin desempate explícito, no se elige.
    assert out["status"] == "HOLD"
    assert out["selected"] is None
    assert "degeneracion" in out["violaciones"]


def test_conflicto_con_preferencia_explicita():
    pesos = PesosHamiltoniano(
        version="1.0.0",
        acciones=("a", "b"),
        h={"a": 0.1, "b": 0.2},
        J={("a", "b"): 5.0},
    )
    out = boolean_candidate_gate(pesos, permitir_reposo=False)
    assert out["status"] == "OK"
    assert out["selected"] == {"a": 1, "b": 0}


def test_restriccion_dura_descarta():
    pesos = PesosHamiltoniano(
        version="1.0.0",
        acciones=("a",),
        h={"a": 0.1},
        J={},
    )
    restr = RestriccionDura("no_a", "no a", lambda x: x["a"] == 1)
    out = boolean_candidate_gate(pesos, [restr])
    assert out["status"] == "OK"
    assert out["selected"] == {"a": 0}


def test_todas_invalidas_reject():
    pesos = PesosHamiltoniano(
        version="1.0.0",
        acciones=("a",),
        h={"a": 0.1},
        J={},
    )
    restr = RestriccionDura("todo", "todo mal", lambda x: True)
    out = boolean_candidate_gate(pesos, [restr])
    assert out["status"] == "REJECT"
    assert out["selected"] is None


def test_empate_hold():
    pesos = PesosHamiltoniano(
        version="1.0.0",
        acciones=("a", "b"),
        h={"a": 1.0, "b": 1.0},
        J={},
        delta_min=0.0,
    )
    out = boolean_candidate_gate(pesos, permitir_reposo=False)
    assert out["status"] == "HOLD"
    assert out["selected"] is None
