"""Command-line interface."""
import argparse
import csv
import json
import sys
from .filter import filter_csv, FilterConfig
from .telegram import send_to_telegram


def main():
    p = argparse.ArgumentParser(
        prog="indo-crypto-leads",
        description="Filter Twitter follower CSVs for Indonesian crypto/web3 leads.",
    )
    p.add_argument("csv", help="Path to Twitter follower CSV (any common format)")
    p.add_argument("--min-followers", type=int, default=100)
    p.add_argument("--max-followers", type=int, default=10000)
    p.add_argument("--min-indo-score", type=int, default=2,
                   help="Minimum Indo signal score (0-7, default 2)")
    p.add_argument("--niche", default="web3",
                   help="Niche keyword set in data/niches/ (web3, nft, defi, trading, ...)")
    p.add_argument("--no-niche", action="store_true",
                   help="Skip niche filter entirely (Indo-only)")
    p.add_argument("--min-posts-per-day", type=float, default=0.0,
                   help="Activity proxy: avg posts/day since account creation")
    p.add_argument("--min-total-posts", type=int, default=0)
    p.add_argument("--output", "-o", help="Write filtered results to CSV file")
    p.add_argument("--json", action="store_true", help="Output JSON instead of CSV/text")
    p.add_argument("--telegram", help="Format: BOT_TOKEN:CHAT_ID — send leads as TG messages")
    p.add_argument("--quiet", "-q", action="store_true", help="Suppress stdout list output")

    args = p.parse_args()

    cfg = FilterConfig(
        min_followers=args.min_followers,
        max_followers=args.max_followers,
        min_indo_score=args.min_indo_score,
        niche=args.niche,
        require_niche=not args.no_niche,
        min_posts_per_day=args.min_posts_per_day,
        min_total_posts=args.min_total_posts,
    )

    leads = filter_csv(args.csv, cfg)
    print(f"matched: {len(leads)} leads", file=sys.stderr)

    if args.output:
        with open(args.output, "w", encoding="utf-8", newline="") as fp:
            w = csv.writer(fp)
            w.writerow(["handle", "name", "url", "followers", "posts", "ppd",
                        "location", "indo_score", "indo_reasons", "niche_hits", "bio"])
            for ld in leads:
                w.writerow([ld.handle, ld.name, ld.url, ld.followers, ld.posts,
                            f"{ld.ppd:.2f}", ld.location, ld.indo_score,
                            ld.indo_reasons, ld.niche_hits, ld.bio])
        print(f"wrote {args.output}", file=sys.stderr)

    if args.telegram:
        try:
            token, chat = args.telegram.split(":", 1)
            # the token format is "digits:hex"; need to split on the SECOND colon
            # so re-split keeping token intact
            parts = args.telegram.split(":")
            if len(parts) < 3:
                raise ValueError("expected BOT_TOKEN:CHAT_ID (token has its own colon)")
            chat_id = parts[-1]
            token = ":".join(parts[:-1])
            sent = send_to_telegram(token, chat_id, leads, header="Indo Crypto Leads")
            print(f"telegram: sent {sent}/{len(leads)}", file=sys.stderr)
        except Exception as e:
            print(f"telegram error: {e}", file=sys.stderr)

    if not args.quiet:
        if args.json:
            json.dump([ld.__dict__ for ld in leads], sys.stdout, indent=2)
        else:
            for ld in leads:
                print(f"{ld.url}  @{ld.handle}  {ld.followers}f  "
                      f"[{ld.indo_reasons} w3×{ld.niche_hits}]  "
                      f"{ld.ppd:.1f}p/d  loc:{ld.location[:30]}")


if __name__ == "__main__":
    main()
