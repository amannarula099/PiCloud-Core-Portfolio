# Scope, provenance and limitations

This portfolio is derived from the private PiCloud Core GitHub archive at the May 2026 source snapshot, not the current running device. The storage, quota, profile, file/folder, activity models and most dashboard code are preserved from that archive. There is no copied private repository history.

## Portfolio-specific changes

- Configuration uses local environment variables with a required freshly generated Django key; the public example file contains no key.
- Paths, allowed hosts, origin settings and personal email addresses are generalized; storage defaults to local ignored directories. Live SMTP, the historical OTP registration/reset implementation and related templates/migration are omitted.
- Django's standard login/logout is used for the local demo. A user creates their own local account; no credentials are seeded. Profile creation relies on the archived idempotent signal.
- The archived owner filtering is preserved, with explicit not-found responses, POST-only folder deletion, safer file responses and narrowed inline content types in the public copy.
- Tests in this portfolio cover selected local functionality and owner isolation using generated synthetic accounts/files. They are not historical capstone benchmark results.
- The historical captured error page and an unused temporary template file are excluded. The production reverse-proxy rules, tunnel, private network settings, databases, uploads, backups, unpublished research materials and mail settings are not included.

## Limits

This is a local demonstration, not a comprehensive production hardening or security audit. The repository does not claim encryption at rest, distributed locking for concurrent quota accounting, rate limiting, backups, malware scanning, universal file preview, or a public deployment recipe. Do not deploy the demo publicly. The original PiCloud project and its live deployment remain separate; portfolio edits do not alter them. Any benchmark or research results should be verified against the original study, not inferred from these local tests.
