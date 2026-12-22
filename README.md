Proxy Cost Calculator
A zero-dependency, client-side web scraping bandwidth and proxy cost calculator. Estimate real monthly GB usage—including HTTP 403/429 retry overhead and rendering weight—and compare volume-tiered rates across proxy providers.
Live Tool: https://proxycalc.github.io/proxy-cost-calculator/
Features
- Real Bandwidth Estimation: Calculate monthly billable GB from request volume, average page weight (with JSON API, HTML, and headless browser presets), and retry overhead.
- Volume-Tiered Pricing: Automatically adjusts per-GB reference rates across <100 GB, 100–999 GB, and 1 TB+ tiers for Rotating Residential, Static ISP, and Datacenter proxies.
- Dynamic Lowest-Cost Tag: Highlights the lowest estimated provider for the current workload.
- One-Click Summary Copy: Export a concise budget breakdown for Slack, Discord, or team reviews.
- Client-Side Only: Runs completely in the browser with no backend or uploaded workload data.
Included Providers (Reference Comparison)
- Webshare
- Decodo (Smartproxy)
- SOAX
- Bright Data
Disclaimer
Reference unit prices reflect typical volume-tiered pay-as-you-go estimates for planning purposes and may vary by contract, region, or promotions. Outbound links may include referral tracking.

## Automated Pricing Diff Pipeline

This repository includes a zero-cost, automated daily pricing check that updates static JSON snapshots and renders them in the **Recent Pricing Changes** section of `index.html`.

### How It Works
1. **Scheduled & Manual Trigger (`.github/workflows/check-prices.yml`)**: Runs daily at `00:00 UTC` (`schedule`) or on demand (`workflow_dispatch`).
2. **API-Based Fetch & Write (No `git checkout`)**: Uses the GitHub Contents API (`GITHUB_TOKEN` with `contents: write`) to fetch `scripts/check_prices.py` and existing JSON files, bypassing runner-side `git fetch` / algorithm mismatch issues.
3. **Diff & Snapshot Generation (`scripts/check_prices.py`)**: Updates `pricing-state.json` (latest baseline snapshot) and appends detected additions/removals to `pricing-changelog.json`.
4. **Frontend Rendering (`index.html`)**: Fetches `./pricing-changelog.json` with cache busting on GitHub Pages, safely escapes output, and displays a baseline fallback message when no diffs have been recorded yet.

### Generated Files
- `pricing-state.json`: Current pricing snapshot used for diff comparisons.
- `pricing-changelog.json`: Chronological list of detected pricing changes (`[]` until a diff occurs).

### Manual Run
1. Open **Actions** -> **Daily Proxy Pricing Diff**.
2. Click **Run workflow** (branch: `main`).
3. Confirm `pages-build-deployment` completes after any JSON update.
