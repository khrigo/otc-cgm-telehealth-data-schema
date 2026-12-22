#!/usr/bin/env python3
"""Validate CGM documents against their JSON Schema plus cross-field business rules.

Usage: validate.py <kind> FILE.json
kinds: order, readings, alert-policy, webhook, reconciliation
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import jsonschema
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
SCHEMAS = {
    "order": "cgm-device-fulfillment-order.schema.json",
    "readings": "glucose-reading-batch.schema.json",
    "alert-policy": "alert-threshold-policy.schema.json",
    "webhook": "partner-webhook-event.schema.json",
    "reconciliation": "reconciliation-record.schema.json",
}
MGDL_PER_MMOL = 18.0182


def _dt(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def schema_errors(kind: str, doc: dict) -> list[str]:
    schema = json.loads((ROOT / "schemas" / SCHEMAS[kind]).read_text())
    v = Draft202012Validator(schema, format_checker=FormatChecker())
    return [e.message for e in sorted(v.iter_errors(doc), key=lambda e: list(e.path))]


def rule_errors(kind: str, doc: dict) -> list[str]:
    errs = []
    if kind == "order":
        if not doc["consent"]["data_sharing"]:
            errs.append("order requires data_sharing consent before submission")
        if _dt(doc["consent"]["captured_at"]) > _dt(doc["created_at"]):
            errs.append("consent captured after order creation")
    elif kind == "readings":
        ts = [_dt(r["ts"]) for r in doc["readings"]]
        if any(b <= a for a, b in zip(ts, ts[1:])):
            errs.append("reading timestamps must be strictly increasing (dedupe before ingest)")
        if ts and ts[-1] > _dt(doc["received_at"]):
            errs.append("reading timestamp later than received_at")
        if doc["unit"] == "mmol/L" and any(r["value"] > 600 / MGDL_PER_MMOL for r in doc["readings"]):
            errs.append("mmol/L value outside plausible range")
    elif kind == "alert-policy":
        t = doc["thresholds"]
        if not (t["urgent_low"] < t["low"] < t["high"] < t["urgent_high"]):
            errs.append("thresholds must satisfy urgent_low < low < high < urgent_high")
    elif kind == "webhook":
        if not doc["signature_verified"]:
            errs.append("unverified webhook must not be processed")
        if _dt(doc["received_at"]) < _dt(doc["occurred_at"]):
            errs.append("received_at precedes occurred_at")
    elif kind == "reconciliation":
        c = doc["checks"]
        if c["acks_received"] > c["orders_expected"] or c["shipments_received"] > c["acks_received"]:
            errs.append("counts must satisfy shipments <= acks <= orders_expected")
        if _dt(doc["window_end"]) <= _dt(doc["window_start"]):
            errs.append("window_end must be after window_start")
        missing = c["orders_expected"] - c["acks_received"]
        listed = sum(1 for d in doc["discrepancies"] if d["kind"] == "missing_ack")
        if listed != missing:
            errs.append("missing_ack discrepancies (%d) do not match counts (%d)" % (listed, missing))
    return errs


def validate(kind: str, doc: dict) -> list[str]:
    errs = schema_errors(kind, doc)
    return errs if errs else rule_errors(kind, doc)


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 2 or argv[0] not in SCHEMAS:
        print(__doc__, file=sys.stderr)
        return 2
    errs = validate(argv[0], json.loads(Path(argv[1]).read_text()))
    for e in errs:
        print("ERROR", e)
    print("VALID" if not errs else "INVALID")
    return 0 if not errs else 1


if __name__ == "__main__":
    sys.exit(main())
