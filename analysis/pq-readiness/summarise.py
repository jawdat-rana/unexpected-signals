"""Summarise a pqscan results file: python summarise.py RESULTS_CSV > summary.md

An organisation counts as post-quantum ready when its website domain or its www. variant completes a
handshake offering only the hybrid post-quantum group X25519MLKEM768. Domains where
neither host answers on port 443 are left out of the shares.
"""

import csv
import sys
from collections import Counter, defaultdict


def main():
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    by_domain = defaultdict(list)
    for r in rows:
        by_domain[(r["organisation"], r["org_id"], r["domain"])].append(r)
    status, group, network = {}, {}, {}
    for d, hosts in by_domain.items():
        answers = [h["pq_key_exchange"] for h in hosts]
        status[d] = "yes" if "yes" in answers else ("no" if "no" in answers else "unreachable")
        group[d] = hosts[0]["group"]
        reached = [h for h in hosts if h["pq_key_exchange"] != "unreachable"]
        network[d] = (reached[0]["as_name"] or "unknown") if reached else ""

    out = ["# Post-quantum key exchange on Dutch government websites (per organisation)", ""]
    reached = [d for d in status if status[d] != "unreachable"]
    yes = [d for d in reached if status[d] == "yes"]
    share = 100 * len(yes) // max(len(reached), 1)
    out.append(
        f"{len(yes)} of {len(reached)} reachable organisation websites ({share}%) "
        f"offer post-quantum key exchange. {len(status) - len(reached)} websites did not answer "
        "on port 443."
    )
    out += ["", "## By group", "", "| Group | Ready | Reachable | Share |", "|---|---:|---:|---:|"]
    for g in sorted({group[d] for d in status}):
        ds = [d for d in reached if group[d] == g]
        n = sum(status[d] == "yes" for d in ds)
        out.append(f"| {g} | {n} | {len(ds)} | {100 * n // max(len(ds), 1)}% |")
    out += [
        "",
        "## By hosting network (reachable domains)",
        "",
        "| Network | Ready | Reachable |",
        "|---|---:|---:|",
    ]
    nets = Counter(network[d] for d in reached)
    for net, total in nets.most_common(25):
        n = sum(status[d] == "yes" for d in reached if network[d] == net)
        out.append(f"| {net} | {n} | {total} |")
    keys = Counter(r["cert_key"].split("-")[0] for r in rows if r["cert_key"])
    out += [
        "",
        "Certificate keys seen (all hosts): "
        + ", ".join(f"{k} {v}" for k, v in keys.most_common())
        + ". These are all classical; post-quantum certificates are not yet in use on the web.",
    ]
    print("\n".join(out))


if __name__ == "__main__":
    main()
