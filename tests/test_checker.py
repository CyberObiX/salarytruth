"""Tests for SalaryTruth."""

import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from checker import (  # noqa: E402
    DEMO_REPORTS,
    DEMO_ROLES,
    SalaryReport,
    check_offer,
    list_cities,
    list_roles,
    log_report,
    lookup_role,
    median,
    rank_roles,
    reports_for_role,
    role_stats,
    search_roles,
    suggest_ask,
    verdict_for_offer,
)

HERE = Path(__file__).parent.parent


class TestMedian(unittest.TestCase):
    def test_odd_count_is_middle_value(self):
        self.assertEqual(median([300, 100, 200]), 200.0)

    def test_even_count_is_average_of_two_middle(self):
        self.assertEqual(median([180000, 200000, 220000, 250000]), 210000.0)

    def test_single_value_is_itself(self):
        self.assertEqual(median([150000]), 150000.0)

    def test_unsorted_input_is_sorted_first(self):
        self.assertEqual(median([500, 100, 300]), 300.0)

    def test_empty_list_raises(self):
        with self.assertRaises(ValueError):
            median([])


class TestVerdictForOffer(unittest.TestCase):
    def test_offer_at_median_is_fair(self):
        self.assertEqual(verdict_for_offer(210000, 210000), "FAIR")

    def test_offer_just_below_90_pct_is_below_market(self):
        # 85.7% of the median.
        self.assertEqual(verdict_for_offer(180000, 210000),
                         "BELOW MARKET")

    def test_offer_exactly_90_pct_is_fair(self):
        self.assertEqual(verdict_for_offer(189000, 210000), "FAIR")

    def test_offer_exactly_110_pct_is_fair(self):
        self.assertEqual(verdict_for_offer(231000, 210000), "FAIR")

    def test_offer_above_110_pct_is_above_market(self):
        # 119.0% of the median.
        self.assertEqual(verdict_for_offer(250000, 210000),
                         "ABOVE MARKET")

    def test_zero_median_raises(self):
        with self.assertRaises(ValueError):
            verdict_for_offer(100000, 0)


class TestLookup(unittest.TestCase):
    def test_lookup_by_name(self):
        role = lookup_role("IT Support Officer")
        self.assertIsNotNone(role)
        self.assertEqual(role.city, "Lagos")

    def test_lookup_with_matching_city(self):
        role = lookup_role("Data Analyst", "Remote")
        self.assertIsNotNone(role)

    def test_lookup_with_wrong_city_returns_none(self):
        self.assertIsNone(lookup_role("Data Analyst", "Lagos"))

    def test_lookup_case_insensitive(self):
        role = lookup_role("hr officer", "lagos")
        self.assertIsNotNone(role)
        self.assertEqual(role.name, "HR Officer")

    def test_lookup_unknown_returns_none(self):
        self.assertIsNone(lookup_role("Astronaut"))

    def test_lookup_empty_input_returns_none(self):
        self.assertIsNone(lookup_role(""))
        self.assertIsNone(lookup_role("   "))
        self.assertIsNone(lookup_role(None))

    def test_demo_roles_count(self):
        self.assertEqual(len(DEMO_ROLES), 10)
        self.assertIn("IT Support Officer", list_roles())
        self.assertIn("Software Developer", list_roles())

    def test_demo_cities(self):
        self.assertEqual(list_cities(),
                         ["Lagos", "Abuja", "Remote", "Kano"])

    def test_demo_reports_count(self):
        self.assertEqual(len(DEMO_REPORTS), 46)
        self.assertEqual(len(reports_for_role("IT Support Officer")), 6)
        self.assertEqual(len(reports_for_role("Software Developer")), 5)
        self.assertEqual(len(reports_for_role("Field Engineer")), 4)


class TestSearchRoles(unittest.TestCase):
    def test_search_by_part_of_name(self):
        found = search_roles("support")
        self.assertEqual([r.name for r in found],
                         ["IT Support Officer"])

    def test_search_case_insensitive(self):
        found = search_roles("ANALYST")
        self.assertEqual([r.name for r in found],
                         ["Cybersecurity Analyst", "Data Analyst"])

    def test_search_by_city_only(self):
        found = search_roles(city="Lagos")
        self.assertEqual(len(found), 5)
        self.assertIn("Software Developer", [r.name for r in found])

    def test_search_remote_roles(self):
        found = search_roles(city="Remote")
        self.assertEqual([r.name for r in found],
                         ["Data Analyst", "Virtual Assistant"])

    def test_search_no_match(self):
        self.assertEqual(search_roles("astronaut"), [])

    def test_search_empty_matches_everything(self):
        self.assertEqual(len(search_roles()), 10)


class TestRoleStats(unittest.TestCase):
    def test_it_support_officer(self):
        stats = role_stats(lookup_role("IT Support Officer", "Lagos"))
        self.assertIsNotNone(stats)
        self.assertEqual(stats.count, 6)
        self.assertEqual(stats.median_ngn, 210000.0)
        self.assertEqual(stats.low_ngn, 180000)
        self.assertEqual(stats.high_ngn, 300000)
        self.assertAlmostEqual(stats.mean_ngn, 221666.67, places=2)

    def test_cybersecurity_analyst(self):
        stats = role_stats(lookup_role("Cybersecurity Analyst", "Lagos"))
        self.assertIsNotNone(stats)
        self.assertEqual(stats.count, 5)
        self.assertEqual(stats.median_ngn, 400000.0)
        self.assertEqual(stats.low_ngn, 350000)
        self.assertEqual(stats.high_ngn, 500000)
        self.assertAlmostEqual(stats.mean_ngn, 416000.0)

    def test_network_administrator(self):
        stats = role_stats(lookup_role("Network Administrator", "Abuja"))
        self.assertIsNotNone(stats)
        self.assertEqual(stats.count, 4)
        self.assertEqual(stats.median_ngn, 310000.0)
        self.assertEqual(stats.low_ngn, 280000)
        self.assertEqual(stats.high_ngn, 350000)

    def test_customer_service_representative(self):
        stats = role_stats(
            lookup_role("Customer Service Representative", "Lagos"))
        self.assertIsNotNone(stats)
        self.assertEqual(stats.count, 5)
        self.assertEqual(stats.median_ngn, 150000.0)
        self.assertEqual(stats.low_ngn, 120000)
        self.assertEqual(stats.high_ngn, 180000)

    def test_data_analyst_even_count_median(self):
        stats = role_stats(lookup_role("Data Analyst", "Remote"))
        self.assertIsNotNone(stats)
        self.assertEqual(stats.count, 4)
        # Sorted: 380000, 400000, 450000, 500000 -> (400000+450000)/2.
        self.assertEqual(stats.median_ngn, 425000.0)
        self.assertEqual(stats.low_ngn, 380000)
        self.assertEqual(stats.high_ngn, 500000)

    def test_software_developer_highest_median(self):
        stats = role_stats(lookup_role("Software Developer", "Lagos"))
        self.assertIsNotNone(stats)
        self.assertEqual(stats.median_ngn, 600000.0)
        self.assertEqual(stats.low_ngn, 500000)
        self.assertEqual(stats.high_ngn, 700000)

    def test_virtual_assistant(self):
        stats = role_stats(lookup_role("Virtual Assistant", "Remote"))
        self.assertIsNotNone(stats)
        self.assertEqual(stats.count, 4)
        self.assertEqual(stats.median_ngn, 170000.0)

    def test_role_with_no_reports_returns_none(self):
        self.assertIsNone(role_stats(
            lookup_role("IT Support Officer", "Lagos"), reports=[]))

    def test_every_finding_mentions_demo(self):
        for role in DEMO_ROLES:
            stats = role_stats(role)
            self.assertIsNotNone(stats)
            self.assertTrue(stats.findings)
            for finding in stats.findings:
                self.assertIn("DEMO", finding)

    def test_suggest_ask_is_median_never_above_high(self):
        for role in DEMO_ROLES:
            stats = role_stats(role)
            ask = suggest_ask(stats)
            self.assertEqual(ask, int(stats.median_ngn))
            self.assertLessEqual(ask, stats.high_ngn)


class TestCheckOffer(unittest.TestCase):
    def test_below_market_offer(self):
        role = lookup_role("IT Support Officer", "Lagos")
        check = check_offer(role, 180000)
        self.assertIsNotNone(check)
        self.assertEqual(check.verdict, "BELOW MARKET")
        self.assertAlmostEqual(check.pct_of_median, 85.71, places=2)
        self.assertEqual(check.ask_for_ngn, 210000)
        self.assertIn("BELOW MARKET", check.explanation)

    def test_fair_offer(self):
        role = lookup_role("IT Support Officer", "Lagos")
        check = check_offer(role, 210000)
        self.assertEqual(check.verdict, "FAIR")
        self.assertAlmostEqual(check.pct_of_median, 100.0)
        self.assertEqual(check.ask_for_ngn, 210000)

    def test_above_market_offer(self):
        role = lookup_role("IT Support Officer", "Lagos")
        check = check_offer(role, 250000)
        self.assertEqual(check.verdict, "ABOVE MARKET")
        self.assertAlmostEqual(check.pct_of_median, 119.05, places=2)

    def test_offer_must_be_positive(self):
        role = lookup_role("IT Support Officer", "Lagos")
        with self.assertRaises(ValueError):
            check_offer(role, 0)
        with self.assertRaises(ValueError):
            check_offer(role, -50000)

    def test_role_with_no_reports_returns_none(self):
        role = lookup_role("IT Support Officer", "Lagos")
        self.assertIsNone(check_offer(role, 200000, reports=[]))


class TestLogReport(unittest.TestCase):
    def test_log_appends_and_returns_entry(self):
        reports = list(DEMO_REPORTS)
        entry = log_report(reports, "IT Support Officer", "Lagos",
                           "Demo Bank", 400000, 5)
        self.assertEqual(len(reports), 47)
        self.assertEqual(entry.role_name, "IT Support Officer")
        self.assertEqual(entry.salary_ngn, 400000)

    def test_logged_report_moves_median(self):
        reports = list(DEMO_REPORTS)
        role = lookup_role("IT Support Officer", "Lagos")
        before = role_stats(role, reports)
        log_report(reports, "IT Support Officer", "Lagos",
                   "Demo Bank", 400000, 5)
        after = role_stats(role, reports)
        self.assertEqual(before.count, 6)
        self.assertEqual(after.count, 7)
        # Sorted: 180000, 180000, 200000, 220000, 250000, 300000, 400000.
        self.assertEqual(after.median_ngn, 220000.0)

    def test_log_unknown_role_raises(self):
        with self.assertRaises(ValueError):
            log_report(list(DEMO_REPORTS), "Astronaut", "Lagos",
                       "Demo Bank", 200000, 2)

    def test_log_blank_employer_raises(self):
        with self.assertRaises(ValueError):
            log_report(list(DEMO_REPORTS), "IT Support Officer", "Lagos",
                       "   ", 200000, 2)

    def test_log_non_positive_salary_raises(self):
        with self.assertRaises(ValueError):
            log_report(list(DEMO_REPORTS), "IT Support Officer", "Lagos",
                       "Demo Bank", 0, 2)

    def test_log_negative_years_raises(self):
        with self.assertRaises(ValueError):
            log_report(list(DEMO_REPORTS), "IT Support Officer", "Lagos",
                       "Demo Bank", 200000, -1)


class TestRanking(unittest.TestCase):
    def test_ranking_covers_all_roles(self):
        ranked = rank_roles()
        self.assertEqual(len(ranked), 10)

    def test_ranking_is_highest_median_first(self):
        ranked = rank_roles()
        medians = [s.median_ngn for s in ranked]
        self.assertEqual(medians, sorted(medians, reverse=True))

    def test_ranking_order(self):
        ranked = rank_roles()
        names = [s.role.name for s in ranked]
        self.assertEqual(names, [
            "Software Developer",
            "Data Analyst",
            "Cybersecurity Analyst",
            "Network Administrator",
            "HR Officer",
            "Field Engineer",
            "Administrative Officer",
            "IT Support Officer",
            "Virtual Assistant",
            "Customer Service Representative",
        ])


class TestCliSmoke(unittest.TestCase):
    def test_cli_example_runs(self):
        result = subprocess.run(
            [sys.executable, str(HERE / "cli.py"), "--example"],
            capture_output=True, text=True, cwd=HERE,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("Software Developer", result.stdout)
        self.assertIn("600,000", result.stdout)
        self.assertIn("IT Support Officer", result.stdout)
        self.assertIn("BELOW MARKET", result.stdout)
        self.assertIn("FAIR", result.stdout)
        self.assertIn("DEMO", result.stdout)

    def test_cli_single_role_runs(self):
        result = subprocess.run(
            [sys.executable, str(HERE / "cli.py"),
             "--role", "IT Support Officer", "--city", "Lagos"],
            capture_output=True, text=True, cwd=HERE,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("210,000", result.stdout)
        self.assertIn("180,000", result.stdout)
        self.assertIn("300,000", result.stdout)

    def test_cli_offer_check_runs(self):
        result = subprocess.run(
            [sys.executable, str(HERE / "cli.py"),
             "--role", "IT Support Officer", "--city", "Lagos",
             "--offer", "180000"],
            capture_output=True, text=True, cwd=HERE,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("BELOW MARKET", result.stdout)
        self.assertIn("85.7%", result.stdout)

    def test_cli_all_roles_runs(self):
        result = subprocess.run(
            [sys.executable, str(HERE / "cli.py"), "--role", "all"],
            capture_output=True, text=True, cwd=HERE,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("Data Analyst", result.stdout)

    def test_cli_search_runs(self):
        result = subprocess.run(
            [sys.executable, str(HERE / "cli.py"),
             "--search", "analyst"],
            capture_output=True, text=True, cwd=HERE,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("Cybersecurity Analyst", result.stdout)
        self.assertIn("Data Analyst", result.stdout)

    def test_cli_unknown_role_exits_nonzero(self):
        result = subprocess.run(
            [sys.executable, str(HERE / "cli.py"),
             "--role", "Astronaut"],
            capture_output=True, text=True, cwd=HERE,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unknown role", result.stdout)

    def test_cli_json_runs(self):
        result = subprocess.run(
            [sys.executable, str(HERE / "cli.py"),
             "--role", "IT Support Officer", "--city", "Lagos",
             "--offer", "180000", "--json"],
            capture_output=True, text=True, cwd=HERE,
        )
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertEqual(data["role"], "IT Support Officer")
        self.assertEqual(data["median_ngn"], 210000.0)
        self.assertEqual(data["verdict"], "BELOW MARKET")
        self.assertEqual(data["ask_for_ngn"], 210000)
        self.assertTrue(data["demo"])

    def test_cli_example_json_runs(self):
        result = subprocess.run(
            [sys.executable, str(HERE / "cli.py"),
             "--example", "--json"],
            capture_output=True, text=True, cwd=HERE,
        )
        self.assertEqual(result.returncode, 0)
        data = json.loads(result.stdout)
        self.assertEqual(len(data), 10)
        self.assertEqual(data[0]["role"], "Software Developer")
        self.assertEqual(data[-1]["role"],
                         "Customer Service Representative")


if __name__ == "__main__":
    unittest.main()
