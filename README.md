# indo-crypto-leads

Smart filter for Twitter/X follower CSVs — surfaces **Indonesian crypto/web3 users** worth reaching out to.

Built for crypto/web3 marketers, KOL teams, and project founders who need targeted Indo audience leads from raw follower exports (TwFollowExporter, TweetScout, Twscrape, etc.).

## What it does

Given a CSV of Twitter follower data, this tool:

1. **Detects Indo users** via multi-signal scoring:
   - Location keywords (Indonesia, kota, provinsi)
   - Indonesian language particles in bio (`yang`, `gw`, `gue`, `dong`, `wkwk`, `mantap`, religious phrases like `alhamdulillah`, `insyaallah`)
   - Indo names in display name or handle
2. **Filters web3/crypto interest** via keyword match in bio/name/handle (`crypto`, `airdrop`, `defi`, `nft`, `wagmi`, `degen`, `0x`, ticker patterns, exchanges, etc.)
3. **Estimates activity** via posts-per-day proxy (no API calls needed)
4. **Auto-detects CSV schema** — supports TwFollowExporter, TweetScout, Twscrape, and custom exports
5. **Outputs** as CSV, JSON, or batched Telegram message

## Why it exists

CSV exports from Twitter scrapers dump everything — Bali yoga teachers, Korean K-pop fans, sports fans, bots. For a crypto project that wants Indo users, you'd hand-filter 5000 rows to find 50 leads. This tool does it in 1 second.

## Quick start

```bash
git clone https://github.com/yourname/indo-crypto-leads
cd indo-crypto-leads
pip install -r requirements.txt

# basic usage
python -m src.cli examples/sample_followers.csv

# strict: 500+ followers, web3 only, active in ~last month
python -m src.cli followers.csv --min-followers 500 --niche web3 --min-posts-per-day 0.5

# output to file
python -m src.cli followers.csv --output leads.csv

# send to Telegram (bot token : chat id)
python -m src.cli followers.csv --telegram 1234567:ABC...:1490667871
```

## Supported CSV formats

Auto-detects these column names (case-insensitive):

| Field | Aliases |
|---|---|
| Handle | `Username`, `Handle`, `user_name`, `screen_name` |
| Name | `Name`, `name`, `display_name` |
| Bio | `Bio`, `bio`, `Biography`, `description` |
| Location | `Location`, `location` |
| Followers | `Followers Count`, `FollowersCount`, `Number of Followers`, `followers_count` |
| Posts | `Posts Count`, `PostCount`, `Number of Tweets`, `tweets_count` |
| Profile URL | `URL`, `UserPageURL`, `User Homepage`, `profile_url` |
| Created | `Created At`, `AccountCreateDate`, `created_at` |

## Scoring system

Each user gets an **Indo score** (0-7):

- `+3` Location matches Indo keyword
- `+2` Bio contains 2+ Indo language particles
- `+1` Bio contains 1 Indo language particle
- `+2` Display name matches Indo name pattern
- `+1` Handle matches Indo name pattern

**Threshold:** default `min-indo-score 2` (requires at least one strong signal).

Plus an optional **web3 hit count** (0-N). Default niche filter requires ≥1 web3 keyword.

## Niches

Built-in niche presets:

- `web3` (default) — crypto, defi, nft, airdrop, etc.
- `nft` — narrower NFT-focused
- `defi` — defi specific
- `trading` — trading/exchanges focused

Custom niche: drop your own keyword list in `data/niches/<name>.txt`, then `--niche <name>`.

## Extending

All keyword lists are plain text files in `data/`. PRs welcome for:
- New regions (`th-crypto`, `vn-crypto`, `ph-crypto`, etc.)
- New niches (`ai`, `gaming`, `defi-lending`, etc.)
- Better Indo signals (slang, regional dialects)

## License

MIT. Use it however you want.

## Contributing

Issues + PRs welcome. Especially around:
- New Indo signal keywords (slang, regional)
- Other regional filters (Thai, Vietnamese, Filipino crypto)
- CSV schema support for new scrapers
- Activity scoring improvements (engagement rate, last-tweet timestamp)
