"""Le schéma JSON (pour les éditeurs et les agents) reste aligné avec le code."""

import json
from pathlib import Path

import pytest

from partiel_pret import pack as P

SCHEMA = json.loads((Path(__file__).resolve().parents[1] / "schema" / "pack.schema.json").read_text(encoding="utf-8"))


def test_memes_champs_que_le_code():
    assert set(SCHEMA["properties"]) == set(P.CHAMPS_PACK)
    assert set(SCHEMA["required"]) == set(P.OBLIGATOIRES_PACK)
    q = SCHEMA["$defs"]["question"]
    assert set(q["properties"]) == set(P.CHAMPS_QUESTION) and set(q["required"]) == set(P.OBLIGATOIRES_QUESTION)
    s = SCHEMA["$defs"]["section"]
    assert set(s["properties"]) == set(P.CHAMPS_SECTION) and set(s["required"]) == set(P.OBLIGATOIRES_SECTION)
    m = SCHEMA["properties"]["meta"]
    assert set(m["properties"]) == set(P.CHAMPS_META) and set(m["required"]) == set(P.OBLIGATOIRES_META)
    assert SCHEMA["properties"]["type_source"]["enum"] == list(P.TYPES_SOURCE)
    assert SCHEMA["properties"]["niveau_scolaire"]["enum"] == list(P.NIVEAUX_SCOLAIRES)
    assert q["properties"]["options"]["maxItems"] == P.MAX_OPTIONS
    assert m["properties"]["bareme_multi"]["enum"] == list(P.BAREMES)
    assert m["properties"]["bareme_multi"]["default"] == P.BAREME_DEFAUT


def test_demo_et_fixture_conformes(demo, pack_valide):
    jsonschema = pytest.importorskip("jsonschema")
    jsonschema.validate(demo, SCHEMA)
    jsonschema.validate(pack_valide, SCHEMA)


def test_schema_refuse_faute_de_frappe(pack_valide):
    jsonschema = pytest.importorskip("jsonschema")
    pack_valide["questions"][0]["reponse"] = [0]
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(pack_valide, SCHEMA)


def test_schema_bareme(pack_valide):
    jsonschema = pytest.importorskip("jsonschema")
    for b in P.BAREMES:
        pack_valide["meta"]["bareme_multi"] = b
        jsonschema.validate(pack_valide, SCHEMA)
    pack_valide["meta"]["bareme_multi"] = "moitié"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(pack_valide, SCHEMA)
