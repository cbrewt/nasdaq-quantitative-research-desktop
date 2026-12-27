# CAL-001 — Historical calendar validation

Approved by user. Strict Mode accepts a contiguous suffix of the reference calendar only when the first trading date is independently verified. STAK: 2025-02-26; SEC exhibit https://www.sec.gov/Archives/edgar/data/2002453/000149315225009229/ex99-1.htm. No other listing dates are presumed. Unknown leading absence, internal/trailing gaps, unexpected dates, duplicates and ordering errors remain blocking. Original evaluator receives only eligible sessions; original multi-trade simulation uses full reference calendar. Existing indicator eligibility and 21-session window remain intact. No historical data fabricated. Existing records remain not replayable. Listing registry is manually curated; further verified listings require evidence. No schema change.

Registry now resides in application/verified_listings.json. Restart application after reviewed registry edits. All Strict Mode candidates are downloaded and validated before signal evaluation; all discrepancies reported together. LSE date 2024-12-19 supported by later annual report and closing announcement; earlier 6-K states December 20. Exact observed suffix must still match; do not infer dates from missing data. Existing runs remain not replayable.

## December 27, 2026 update for Rank One Computing

The original CAL-001 decision above remains the default. This update adds a separate, per-run choice for the single reviewed Yahoo Finance coverage issue below. It does not classify an absent price as a market holiday or change the listing date.

### Evidence

- Rank One Computing reported that ROC began trading on February 20, 2026 in [Form 10-K, Item 5](https://www.sec.gov/Archives/edgar/data/2077709/000121390026037484/ea0283745-10k_rankone.htm).
- [Yahoo Finance daily prices during the listing week](https://finance.yahoo.com/quote/ROC/history/?period1=1771459200&period2=1772064000) start on February 23. On December 27 the application downloader using yfinance 1.7.0 returned 213 ROC sessions from February 23 through December 24, 2026. The QQQ reference and RAVE each returned 502 sessions from December 24, 2024 through December 24, 2026.
- The original Strict Mode error counted 288 pre-listing sessions and the missing listing day. No other ROC session was absent in that download. Providers can revise their data.

### Operation

When a Strict Mode scan includes ROC and the window includes the listing, the confirmation offers two choices. **Require listing day** uses normal CAL-001 validation. **Use available history** accepts the documented Yahoo start for this run only. If the listing price is present, both use it. Cancel leaves the scan untouched.

The opt-in requires the exact ticker and independently verified listing date, the documented next QQQ session, at least 21 observed sessions and a complete, ordered series from that next session through the scan date. No other gap is permitted. The run still stops for invalid data, unreviewed omissions or a stale reference end date. The option does not backfill, estimate or mix prices from different vendors. Starting one session later can change indicator warmup and early signals. Other symbols retain their own calendars. Full QQQ dates still drive simulated entries and exits.

The status and integrated Word report disclose shortened coverage. The historical worker adds the choice, actual dates, counts and source references to the HISTORY_COVERAGE input artifact for Strict Mode when a run is archived. The provider response and original handoff remain intact. For programmatic replay, use the recorded use_available_history keyword with the matching code and listing registry. The legacy handoff alone does not contain this per-run choice. Historical checkpoint scripts remain scoped to the original release.

A valid Strict Mode run with no completed trades now produces a report with unavailable performance statistics. The returned analysis retains its original null statistics. The embedded V1.2 code, screening filters, trade rules, Research Mode and MySQL schema are unchanged.
