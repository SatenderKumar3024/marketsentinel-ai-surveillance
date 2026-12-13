# Authenticated local casebook

Public Pages is a static synthetic replay. The optional loopback Python server adds a SQLite casebook with distinct viewer and analyst bearer roles. Configure high-entropy tokens of at least 24 characters through the environment; never commit secrets. Example (POSIX):

~~~sh
export MARKETSENTINEL_VIEWER_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
export MARKETSENTINEL_ANALYST_TOKEN="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
python -m marketsentinel serve --case-db output/cases.sqlite3 --checkpoint-dir anchors
~~~

Use the relevant token in the local investigation panel. Viewer can read; analyst can read and record a disposition. Tokens are not stored by the application in browser storage. Missing/invalid credentials and viewer writes return 403. Cases are keyed by signed fixture head; a restart creates fresh fixtures, while previous fixture data and reviews remain available. Use List stored fixtures, copy a previous head into the optional field, then Load stored reviews. Writes from the UI apply only to the current replay. Review records and access-denial logs persist. The audit log is hash-linked, not externally signed or protected from complete database replacement.

| Local endpoint | Role |
|---|---|
| GET /api/fixtures | viewer / analyst |
| GET /api/evidence?head=... | viewer / analyst |
| GET /api/reviews?head=... | viewer / analyst |
| GET /api/audit | viewer / analyst |
| POST /api/reviews | analyst |

The loopback service checks Host and POST Origin, bounds review input, and does not offer production identity management, TLS, rate limiting, tenancy or remote access. Public fixture data is synthetic. Keep the case database and trust-anchor directory outside the served directory. Never use real client data or trading credentials.
