# Data-Design Notes

- **Pseudonymous references.** Fulfilment and data partners receive `member_ref` tokens and tokenized addresses only; mapping to identity stays inside the telehealth platform.
- **Consent before fulfilment.** An order cannot move past `created` without recorded data-sharing consent captured before order creation.
- **Raw-first webhook persistence.** Partner events are stored unmodified with signature-verification outcome, then processed asynchronously; duplicates and out-of-order events are marked rather than dropped, enabling replay.
- **Reconciliation as a safety net.** A scheduled job compares expected acknowledgements, shipments and data syncs against received events and emits discrepancies with an explicit action (poll, resubmit, escalate).
- **Time series hygiene.** Readings are deduplicated and strictly ordered before ingest; sensor serials are hashed; quality flags distinguish warm-up and sensor errors from true out-of-range values.
- **Coaching thresholds, not alarms.** Alert policies route non-urgent excursions to coaching workflows and urgent ones to a clinician queue; device-native alarms remain the member's primary safety mechanism.
- **Units.** Schemas support mg/dL and mmol/L (1 mmol/L ≈ 18.018 mg/dL); a batch uses a single unit.
