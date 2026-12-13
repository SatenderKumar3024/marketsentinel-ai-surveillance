# Threat model

![Trust boundaries](assets/architecture.svg)

| Threat | Laboratory control | Residual risk |
|---|---|---|
| Modified event | Ed25519 signature check | trusted producer could lie |
| Unauthorized producer | source allowlist and trusted key | no production PKI/key rotation |
| Replayed/omitted sequence | strict expected sequence | rejected gap requires correct packet; no distributed recovery |
| Malformed data | exact fields, bounded integer/string checks | not a hardened public endpoint |
| Invalid order lifecycle | book consistency checks | no full exchange matching rules |
| Altered/truncated evidence | linked SHA-256 and signed checkpoint | full replacement of dataset plus anchor is not detectable |
| Unavailable model | explicit no-score state and service incident | model outage simulated, not chaos test |
| Analyst misuse | browser-local review plus optional viewer/analyst role-gated SQLite casebook | no production IAM or externally immutable analyst log |

The producer and checkpoint signing keys are distinct. The checkpoint public key is exported separately from the checkpoint signature, but the generated web artifact is a single trust domain. Browser verification also checks that every displayed row matches its hashed evidence record. In production, pin trusted keys independently and store signed checkpoints off-host. No confidential information is present; local API binds to loopback and checks Host and write Origin. GitHub Pages is a static replay, not an authenticated service.

Design inspiration, not compliance certification: [NIST SSDF](https://csrc.nist.gov/publications/detail/sp/800-218/final), [OWASP API Security](https://owasp.org/www-project-api-security/), [SEC Market Access Rule](https://www.sec.gov/rules-regulations/2010/11/risk-management-controls-brokers-or-dealers-market-access).

An export can be verified offline with `python -m marketsentinel.verify_export investigation.json --trusted-key HEX`. Without an independently obtained key, verification establishes internal consistency only. Analyst notes are not covered by the fixture signature.

Model snapshot alteration is checked through SHA-256 and Ed25519 manifest signatures. Separate operator trust-anchor export is available via --checkpoint-dir; it is not independently operated immutable storage. The optional casebook uses distinct environment role tokens. Audit rows are hash-linked; database-owner replacement remains a residual risk. See [local casebook](local-casebook.md).
