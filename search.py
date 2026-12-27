#!/usr/bin/env python3
"""Instant CLI search & prompt-pack generator for the Video Game Rendering Industry Lexicon."""
import argparse
import json
import os
import sys

LEXICON_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game_rendering_lexicon.json")


def main():
    ap = argparse.ArgumentParser(description="Search the 2,000+ term Video Game Rendering Lexicon.")
    ap.add_argument("query", nargs="*", help="Space-separated keywords (all must match)")
    ap.add_argument("-d", "--domain", help="Filter by 2-digit domain ID (01..11)")
    ap.add_argument("-s", "--subcategory", help="Substring filter on subcategory")
    ap.add_argument("-t", "--tag", help="Filter by exact tag")
    ap.add_argument("--prompt-pack", help="Comma-separated topics (OR match) to emit a prompt keyword list")
    ap.add_argument("-n", "--limit", type=int, default=30, help="Max results to display (default 30)")
    ap.add_argument("--stats", action="store_true", help="Print lexicon statistics")
    args = ap.parse_args()

    with open(LEXICON_PATH, encoding="utf-8") as f:
        data = json.load(f)

    if args.stats:
        print(json.dumps(data["stats"], indent=2))
        for d in data["domains"]:
            print(f"  {d['domain_id']} | {d['count']:4d} | {d['domain_name']}")
        return

    entries = data["entries"]
    if args.domain:
        did = args.domain.zfill(2)
        entries = [e for e in entries if e["domain_id"] == did]
    if args.subcategory:
        sc = args.subcategory.lower()
        entries = [e for e in entries if sc in e["subcategory"].lower()]
    if args.tag:
        tg = args.tag.lower()
        entries = [e for e in entries if tg in e["tags"]]

    if args.prompt_pack:
        topics = [x.strip().lower() for x in args.prompt_pack.split(",") if x.strip()]
        matched = []
        for e in entries:
            hay = " ".join([e["term"], " ".join(e["aliases"]), e["subcategory"], e["definition"], e["formula_or_tool"], " ".join(e["tags"])]).lower()
            if any(tp in hay for tp in topics):
                matched.append(e)
        print(f"# Matched {len(matched)} terms (showing first {min(args.limit, len(matched))}):")
        print(", ".join(e["term"] for e in matched[:args.limit]))
        return

    if args.query:
        qterms = [q.lower() for q in args.query]
        filtered = []
        for e in entries:
            hay = " ".join([e["id"], e["term"], " ".join(e["aliases"]), e["subcategory"], e["definition"], e["formula_or_tool"], " ".join(e["tags"])]).lower()
            if all(q in hay for q in qterms):
                filtered.append(e)
        entries = filtered

    print(f"Found {len(entries)} matching entries (showing {min(args.limit, len(entries))}):\n")
    for e in entries[:args.limit]:
        al = f" ({', '.join(e['aliases'])})" if e["aliases"] else ""
        print(f"[{e['id']}] {e['term']}{al}  —  D{e['domain_id']}: {e['subcategory']}")
        print(f"    {e['definition']}")
        print(f"    Formula/Tool: {e['formula_or_tool']}")


if __name__ == "__main__":
    main()
