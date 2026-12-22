# OTC CGM Telehealth Data Schemas

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25539412.svg)](https://doi.org/10.5281/zenodo.25539412)

JSON Schemas, cross-field validation rules and a test suite for integrating over-the-counter continuous glucose monitoring (CGM) into a telehealth weight-management program: device fulfilment, glucose time-series ingestion, coaching alert thresholds and partner webhook reconciliation. This repository is the open-source companion artifact to *"Adding Over-the-Counter Continuous Glucose Monitoring to a Telehealth Weight-Management Program: Partner Review, Fulfilment Integration and Data-Design Considerations"* (DOI: [10.2139/ssrn.7807921](https://doi.org/10.2139/ssrn.7807921)).

> **Disclaimer:** Partner-agnostic architectural templates. All example data is synthetic; no patient data, vendor credentials or proprietary identifiers are included. Threshold values are illustrative and are not medical advice.

## Schemas (JSON Schema draft 2020-12)

| Schema | Purpose |
|---|---|
| `schemas/cgm-device-fulfillment-order.schema.json` | Sensor order with pseudonymous member reference, idempotency key, subscription cadence, tokenized shipping, consent, and status-dependent requirements (ack ID, tracking). |
| `schemas/glucose-reading-batch.schema.json` | Batched interstitial glucose readings with unit, hashed sensor serial, trend arrows and quality flags. |
| `schemas/alert-threshold-policy.schema.json` | Urgent-low / low / high / urgent-high thresholds, sustain window, quiet hours and escalation routes. |
| `schemas/partner-webhook-event.schema.json` | Raw-persisted partner events with signature verification, attempt count and processing state. |
| `schemas/reconciliation-record.schema.json` | Expected vs. received acknowledgements, shipments and data syncs with actionable discrepancies. |

Cross-field rules that JSON Schema cannot express (threshold ordering, strictly increasing timestamps, consent timing, count consistency, unverified webhooks) live in `tools/validate.py`. Design rationale: `docs/data-design.md`.

## Quick start

```bash
pip install -r requirements.txt
python tools/validate.py order examples/valid/order.json              # VALID
python tools/validate.py alert-policy examples/invalid/alert-policy-misordered.json   # INVALID
pytest -q
```

## Repository structure

```text
.
├── CITATION.cff
├── LICENSE
├── README.md
├── docs/data-design.md
├── examples/{valid,invalid}/
├── schemas/
├── tests/test_schemas.py
└── tools/validate.py
```

## Citation

> Khrypchenko, I. (2026). Adding Over-the-Counter Continuous Glucose Monitoring to a Telehealth Weight-Management Program: Partner Review, Fulfilment Integration and Data-Design Considerations. *SSRN Electronic Journal*. https://doi.org/10.2139/ssrn.7807921

## License

MIT © Ihor Khrypchenko
