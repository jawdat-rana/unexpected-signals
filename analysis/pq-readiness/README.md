# Is Dutch government quantum-ready?

A scan of which Dutch government websites offer post-quantum key exchange in TLS, the
protection against "harvest now, decrypt later": traffic recorded today and decrypted once
a large quantum computer exists.

| File | What it is |
|---|---|
| `build_domains.py` | Builds `domains.csv` from the algorithm register: each organisation's most used contact e-mail domain. `python build_domains.py register.csv > domains.csv` (register.csv from the `raw-algorithm-register` branch). |
| `comparison.csv` | Banks, companies and two controls (Google, Cloudflare) for comparison. |
| `scan/` | The scanner (Go, standard library only). For each domain it tries the apex and `www.` on port 443: one handshake offering only X25519MLKEM768, one normal handshake for TLS version, certificate and IP. |
| `summarise.py` | Turns `results.csv` into `summary.md`. |
| `fetch.sh`, `fetch.toml` | The `fetch` workflow runs the scan and keeps each run on the `raw-pq-readiness` branch, so readiness can be tracked over time. |

## Caveats

- This measures key exchange only, on the public website. It says nothing about internal
  systems, e-mail, VPNs or signatures, and certificates on the web are still classical everywhere.
- The domain is taken from contact e-mail addresses, so for some organisations it is not their
  main website (ministries often publish on rijksoverheid.nl). Unreachable domains are left out
  of the shares.
- A "yes" usually reflects the hosting or CDN provider's defaults rather than a decision by
  the organisation; the hosting network column shows this.
- Only organisations that publish in the algorithm register are covered (about 300).
