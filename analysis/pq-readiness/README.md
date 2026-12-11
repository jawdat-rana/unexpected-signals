# Is Dutch government quantum-ready?

A scan of which Dutch government websites offer post-quantum key exchange in TLS, the
protection against "harvest now, decrypt later": traffic recorded today and decrypted once
a large quantum computer exists.

| File | What it is |
|---|---|
| `build_domains.py` | Builds `domains.csv` from the government almanac (Register van Overheidsorganisaties, CC-0): every current municipality, province, water board, central government body, independent agency (ZBO) and regional body with a listed website, about 890 organisations. `python build_domains.py exportOO.xml > domains.csv` (exportOO.xml from the `raw-gov-almanac` branch; `gh workflow run fetch -f name=gov-almanac` refreshes it). |
| `comparison.csv` | Banks, companies and two controls (Google, Cloudflare) for comparison. |
| `scan/` | The scanner (Go, standard library only). For each domain it tries the apex and `www.` on port 443: one handshake offering only X25519MLKEM768, one normal handshake for TLS version, certificate and IP. |
| `summarise.py` | Turns `results.csv` into `summary.md`. |
| `fetch.sh`, `fetch.toml` | The `fetch` workflow runs the scan and keeps each run on the `raw-pq-readiness` branch, so readiness can be tracked over time. |

## Caveats

- This measures key exchange only, on the public website. It says nothing about internal
  systems, e-mail, VPNs or signatures, and certificates on the web are still classical everywhere.
- Each organisation is scored on the first website the almanac lists for it. Organisations
  that share a site (ministries on rijksoverheid.nl, courts on rechtspraak.nl) share its result.
  Unreachable websites are left out of the shares.
- A "yes" usually reflects the hosting or CDN provider's defaults rather than a decision by
  the organisation; the hosting network column shows this.
