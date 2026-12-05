# Changelog

Формат: [Keep a Changelog](https://keepachangelog.com/uk/1.1.0/), версіонування: SemVer.

## [Unreleased]

### Fixed
- `notifications.send_order_notification()` повертає `False` і логує `ERROR`, коли брокер недоступний (INC-001, CAPA-1).

### Added
- Runbook RB-001, `docs/slo.yaml`, Error Budget Policy, RFC-001 з CCB-протоколом, пакет інциденту INC-001, SWEBOK Maintenance Plan.
- Регресійні тести `tests/test_notifications.py`.

## [1.1.0] - 2026-11
### Added
- OpenAPI-контракт 1.1.0, база знань Documentation as Code (ЛР10–11).
