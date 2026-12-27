"""Offline Strict Mode regression cases. Synthetic prices, real session boundaries."""
import sys
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd
from docx import Document

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from nasdaq_research.application import historical, strict_capture as strict
from Backtesting_Engine import market_data_provider, multi_stock_backtest
from Backtesting_Engine.screener_handoff import BacktestSettings, ScreenerHandoff, ScreenerSettings


IPO = date(2026, 2, 20)
FIRST_YAHOO = date(2026, 2, 23)
HOLIDAYS = """
2024-12-25 2025-01-01 2025-01-09 2025-01-20 2025-02-17 2025-04-18 2025-05-26
2025-06-19 2025-07-04 2025-09-01 2025-11-27 2025-12-25 2026-01-01 2026-01-19
2026-02-16 2026-04-03 2026-05-25 2026-06-19 2026-07-03 2026-09-07 2026-11-26
""".split()
DATES = [d.date() for d in pd.bdate_range("2024-12-24", "2026-12-24")
         if str(d.date()) not in HOLIDAYS]
OBSERVED = DATES[289:]


def frame(dates):
    return pd.DataFrame(dict(Open=3., High=3.1, Low=2.9, Close=3., Volume=1000),
                        index=pd.to_datetime(dates))


class HistoryCoverage(unittest.TestCase):
    def test_real_calendar_boundaries_and_explicit_consent(self):
        self.assertEqual((len(DATES), DATES[288], OBSERVED[0]), (502, IPO, FIRST_YAHOO))
        self.assertEqual(strict.VERIFIED_LISTINGS["ROC"][0], IPO)
        with self.assertRaisesRegex(ValueError, r"2026-02-20.*Use available history"):
            strict.eligible_calendar("ROC", DATES, OBSERVED)
        self.assertEqual(strict.eligible_calendar("ROC", DATES, OBSERVED,
                         use_available_history=True), OBSERVED)

    def test_prefer_complete_ipo_and_never_shorten_later_windows(self):
        for available in [False, True]:
            for dates, observed in [(DATES, DATES[288:]), (OBSERVED, OBSERVED),
                                    (DATES[-60:], DATES[-60:]), (DATES, DATES)]:
                ticker = "RAVE" if observed == DATES else "ROC"
                self.assertEqual(strict.eligible_calendar(ticker, dates, observed,
                                 use_available_history=available), observed)

    def test_no_other_discrepancy_is_accepted(self):
        for ticker, observed in [
            ("RAVE", OBSERVED), ("ROC", OBSERVED[1:]), ("ROC", OBSERVED[:-1]),
            ("ROC", OBSERVED[:99] + OBSERVED[100:]), ("ROC", OBSERVED[::-1]),
            ("ROC", OBSERVED + OBSERVED[-1:]), ("ROC", [DATES[287]] + OBSERVED),
            ("ROC", OBSERVED + [date(2026, 12, 25)]), ("ROC", []),
        ]:
            with self.subTest(ticker=ticker, count=len(observed)):
                with self.assertRaises(ValueError):
                    strict.eligible_calendar(ticker, DATES, observed, use_available_history=True)
        with self.assertRaises(ValueError):
            strict.eligible_calendar("ROC", DATES[:300], OBSERVED[:11], use_available_history=True)
        with self.assertRaises(ValueError):
            strict.eligible_calendar("ROC", DATES[:288] + OBSERVED, OBSERVED,
                                     use_available_history=True)
        with patch.dict(strict.VERIFIED_LISTINGS, {"ABC": (IPO, "https://example.org")}):
            with self.assertRaises(ValueError):
                strict.eligible_calendar("ABC", DATES, OBSERVED, use_available_history=True)

    def test_no_signals_evaluated_if_another_stock_has_gaps(self):
        with patch.object(strict, "download_historical_prices",
                          side_effect=[frame(OBSERVED), frame(DATES[:-1])]), \
             patch.object(strict, "evaluate_historical_period") as evaluate:
            with self.assertRaisesRegex(ValueError, "RAVE.*2026-12-24"):
                strict.run_multi_stock_backtest(["ROC", "RAVE"], DATES, use_available_history=True)
            evaluate.assert_not_called()

    def test_per_symbol_windows_and_full_reference_calendar(self):
        with patch.object(strict, "download_historical_prices",
                          side_effect=[frame(OBSERVED), frame(DATES)]), \
             patch.object(strict, "evaluate_historical_period", return_value=[]) as evaluate, \
             patch.object(strict, "analyze_historical_signals",
                          wraps=strict.analyze_historical_signals) as analyze:
            result = strict.run_multi_stock_backtest(["ROC", "RAVE"], DATES,
                                                     use_available_history=True)
        self.assertEqual([c.kwargs["trading_dates"] for c in evaluate.call_args_list],
                         [OBSERVED, DATES])
        self.assertEqual(analyze.call_args.kwargs["trading_dates"], DATES)
        self.assertEqual(len(result.coverage), 1)
        self.assertEqual(result.coverage[0].sessions, 213)
        self.assertEqual(result.coverage[0].first, FIRST_YAHOO)

    def test_stale_qqq_must_not_shorten_the_run(self):
        handoff = ScreenerHandoff(1, "test", DATES[-1], ("ROC",),
                                  ScreenerSettings(10, 1, 10, True), BacktestSettings(2, 5, .5),
                                  Path("handoff.json"))
        with patch.object(market_data_provider, "download_historical_prices",
                          return_value=frame(DATES[:-1])), patch.object(strict, "download_historical_prices") as prices:
            with self.assertRaisesRegex(strict.HandoffBacktestError, "QQQ.*2026-12-24"):
                strict.run_screener_backtest(handoff, use_available_history=True)
            prices.assert_not_called()

    def test_calendar_does_not_rewrite_actual_history(self):
        observed = OBSERVED[:45]
        data = frame(observed)
        values = [2*(1.022**i)+.12*((i%7)/7) for i in range(len(data))]
        data["Open"] = data["Close"] = values
        data["High"], data["Low"] = data["Open"]+.1, data["Open"]-.1
        data["Volume"] = [1000 + i*30 for i in range(len(data))]
        original = data.copy()
        with patch.object(multi_stock_backtest, "download_historical_prices", return_value=data):
            baseline = multi_stock_backtest.run_multi_stock_backtest(["ROC"], observed)
        with patch.object(strict, "download_historical_prices", return_value=data):
            actual = strict.run_multi_stock_backtest(["ROC"], DATES[:289+45],
                                                     use_available_history=True)
        self.assertEqual(actual.analysis, baseline.analysis)
        self.assertEqual(actual.signal_counts, baseline.signal_counts)
        pd.testing.assert_frame_equal(data, original)

    def test_integrated_report_preserves_unavailable_statistics(self):
        with TemporaryDirectory() as folder:
            folder = Path(folder)
            source = folder / "screen.docx"
            h = ScreenerHandoff(1, "test", OBSERVED[41], ("ROC",),
                                ScreenerSettings(10, 1, 10, True), BacktestSettings(2, 5, .5),
                                folder / "handoff.json")
            doc = Document()
            doc.add_paragraph(f"NASDAQ 21-SESSION STOCK SCREEN {h.scan_date:%b %d, %Y}")
            table = doc.add_table(rows=2, cols=1)
            table.cell(0, 0).text = "Symbol"
            table.cell(1, 0).text = "ROC"
            doc.save(source)
            before = source.read_bytes()
            with patch.object(market_data_provider, "download_historical_prices",
                              return_value=frame(DATES[:289+42])), \
                 patch.object(strict, "download_historical_prices", return_value=frame(OBSERVED[:42])):
                result, path = historical.historical(h, source, use_available_history=True)
            self.assertEqual(before, source.read_bytes())
            self.assertIsNone(result.backtest.analysis.statistics)
            report = Document(path)
            text = "\n".join(p.text for p in report.paragraphs)
            self.assertIn("2026-02-23", text)
            self.assertIn("2026-02-20", text)
            self.assertIn("No completed trades", text)
            self.assertEqual(report.tables[-1].rows[-1].cells[1].text, "N/A")


if __name__ == "__main__":
    unittest.main()
