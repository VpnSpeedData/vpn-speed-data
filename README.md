# VPN Speed Data: measured VPN speeds by provider and city

Measured speeds of commercial VPNs (NordVPN, Proton VPN, Surfshark), city by city, from
**[vpnspeeddata.com](https://vpnspeeddata.com/)**.

A test machine connects to each VPN server city in turn, around the clock, and runs a speed
test through the tunnel. The results are published as they are, good or bad.

<!-- stats -->
**Snapshot of 10 December 2026:** 385 provider–city rows, 100 countries, built from 30,771 successful tests run between 10 November 2026 and 10 December 2026.
<!-- /stats -->

Updated automatically every day at 06:30 UTC.

## Files

| File | What it is |
|---|---|
| [`medians-30d.csv`](medians-30d.csv) | The latest figures: one row per provider per city, medians over the last 30 days. The same as the [live file](https://vpnspeeddata.com/data/medians-30d.csv) on the site that day. |
| [`history.csv`](history.csv) | One snapshot per day, every day since 4 December 2026, with a `snapshot_date` column. Each snapshot is a 30-day window, so snapshots from consecutive days overlap. Use one snapshot per month if you need figures that don't overlap. |

The always-current version is on the site: <https://vpnspeeddata.com/data/medians-30d.csv>

## How the figures are made

- **Medians, not averages.** One very slow or very fast test can't move a median much.
- **5 successful tests or more.** A city only appears once it has at least 5 successful tests in the window.
- **Test servers in the right country.** Results measured against a test server in another country are left out (since 27 November 2026 each city is pinned to test servers in its own country).
- **Virtual locations are flagged.** Some providers sell an address in one country from a server in another. A server that answers our London test machine too fast to be in the city it's named after has `virtual_location = yes`. The site leaves those servers out of every ranking.
- **Only summary figures.** Single test results are not published.

Full details: [methodology](https://vpnspeeddata.com/methodology/).

## Columns

| Column | Meaning |
|---|---|
| `snapshot_date` | Day (UTC) the snapshot was taken (`history.csv` only) |
| `provider` | VPN provider |
| `location_code` | The site's code for the server city, e.g. `uk-lon` |
| `country` | Country the provider says the server is in |
| `city` | City the provider says the server is in |
| `successful_tests` | Tests that finished in the last 30 days |
| `counted_tests` | Tests started in the last 30 days, successful or not |
| `pass_rate_pct` | `successful_tests / counted_tests`, in percent |
| `median_download_mbps` | Median download, Mbit/s |
| `p25_download_mbps` | 25th percentile download, Mbit/s |
| `p75_download_mbps` | 75th percentile download, Mbit/s |
| `median_upload_mbps` | Median upload, Mbit/s |
| `median_ping_ms` | Median ping, ms |
| `median_jitter_ms` | Median jitter, ms |
| `first_success` | First successful test in the window (UTC) |
| `last_success` | Last successful test in the window (UTC) |
| `virtual_location` | `yes` when the server answers too fast to be in the city it is named after |

## Things to know before you use it

- **All tests run from one machine in London.** Distance matters: cities far from London have higher ping and usually lower speeds. These are not speeds a user in that city would get.
- **Different start dates.** Proton VPN testing began on 17 November 2026, so its early snapshots cover fewer than 30 days. The `first_success` column shows where each row's data starts.

## Quick start

```python
import pandas as pd

df = pd.read_csv("https://vpnspeeddata.com/data/medians-30d.csv")
df = df[df.virtual_location == "no"]
print(df.groupby("provider")["median_download_mbps"].median())
```

## Licence and credit

[CC BY 4.0](LICENSE). You may use, share and adapt the data, including commercially.
Please credit **VPN Speed Data** with a link to <https://vpnspeeddata.com/>, and give the date
of the figures you used. For example:

> Source: [VPN Speed Data](https://vpnspeeddata.com/), figures of 4 December 2026.

## Links

[Website](https://vpnspeeddata.com/) · [Methodology](https://vpnspeeddata.com/methodology/) ·
[Monthly reports](https://vpnspeeddata.com/blog/) · [X](https://x.com/Vpnspeeddata)
