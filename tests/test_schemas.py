import json
import sys
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from validate import SCHEMAS, main, validate  # noqa: E402

KIND = lambda name: next(k for k in sorted(SCHEMAS, key=len, reverse=True) if name.startswith(k))


@pytest.mark.parametrize("schema", sorted((ROOT / "schemas").glob("*.json")), ids=lambda p: p.name)
def test_schema_well_formed(schema):
    Draft202012Validator.check_schema(json.loads(schema.read_text()))


@pytest.mark.parametrize("path", sorted((ROOT / "examples/valid").glob("*.json")), ids=lambda p: p.name)
def test_valid_examples(path):
    assert validate(KIND(path.stem), json.loads(path.read_text())) == []


@pytest.mark.parametrize("path", sorted((ROOT / "examples/invalid").glob("*.json")), ids=lambda p: p.name)
def test_invalid_examples(path):
    assert validate(KIND(path.stem), json.loads(path.read_text())) != []


def test_every_schema_has_valid_example():
    kinds = {KIND(p.stem) for p in (ROOT / "examples/valid").glob("*.json")}
    assert kinds == set(SCHEMAS)


def test_reading_value_bounds():
    doc = json.loads((ROOT / "examples/valid/readings.json").read_text())
    doc["readings"][0]["value"] = 900
    assert validate("readings", doc)


def test_bad_timestamp_format_rejected():
    doc = json.loads((ROOT / "examples/valid/webhook.json").read_text())
    doc["occurred_at"] = "yesterday"
    assert validate("webhook", doc)


def test_cli():
    assert main(["order", str(ROOT / "examples/valid/order.json")]) == 0
    assert main(["order", str(ROOT / "examples/invalid/order-no-consent.json")]) == 1
    assert main(["nope", "x"]) == 2
