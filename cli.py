"""Command-line interface for SalaryTruth.

Usage:
    python cli.py --example
    python cli.py --role "IT Support Officer" --city Lagos
    python cli.py --role "IT Support Officer" --offer 180000
    python cli.py --role all
    python cli.py --search support --city Lagos
    python cli.py --interactive
    python cli.py --example --json

Run without arguments to be prompted interactively.

All roles, cities, employers and salary figures are fictional
DEMO data. This tool has no live data source and says nothing
about what any real employer pays.
"""

from __future__ import annotations

import argparse
import json
import sys

from checker import (
    DEMO_REPORTS,
    DEMO_ROLES,
    OfferCheck,
    RoleStats,
    check_offer,
    log_report,
    lookup_role,
    rank_roles,
    role_stats,
    search_roles,
    suggest_ask,
)

# Reports logged in this session start from a copy of the DEMO log,
# so the built-in DEMO data is never changed by a session.
SESSION_REPORTS = list(DEMO_REPORTS)


def _print_stats(stats: RoleStats) -> None:
    role = stats.role
    print(f"\n{role.name} — {role.city} — DEMO data")
    print(f"Reports: {stats.count} anonymised DEMO report(s)")
    print(f"Median: ₦{stats.median_ngn:,.0f}/month")
    print(f"Range:  ₦{stats.low_ngn:,}/month (low) — "
          f"₦{stats.high_ngn:,}/month (high)")
    print(f"Mean:   ₦{stats.mean_ngn:,.0f}/month (shown for comparison; "
          f"the median is the headline figure)")
    print(f"What to ask for: ₦{suggest_ask(stats):,}/month "
          f"(the median — never above the top of the range)")
    print("=" * 60)
    print("Reports:")
    for report in stats.reports:
        print(f"  {report.employer} — ₦{report.salary_ngn:,}/month — "
              f"{report.years_experience} yr(s) experience")
    print("\nHow the numbers are worked out:")
    for finding in stats.findings:
        print(f"  - {finding}")


def _print_offer(check: OfferCheck) -> None:
    role = check.role
    print(f"\nOffer check — {role.name} in {role.city} (DEMO data)")
    print(f"Offer: ₦{check.offer_ngn:,}/month — "
          f"{check.pct_of_median:.1f}% of the DEMO median "
          f"(₦{check.stats.median_ngn:,.0f}/month)")
    print(f"Verdict: {check.verdict}")
    print(f"What to ask for: ₦{check.ask_for_ngn:,}/month (the median)")
    print(f"Reported range: ₦{check.stats.low_ngn:,}/month — "
          f"₦{check.stats.high_ngn:,}/month "
          f"({check.stats.count} DEMO report(s))")
    print(f"\n{check.explanation}")


def _print_ranked(stats_list: list[RoleStats]) -> None:
    print("\nSalaryTruth — median monthly salary by role (DEMO data)")
    print("=" * 60)
    for i, stats in enumerate(stats_list, start=1):
        print(f"{i}. {stats.role.name} — {stats.role.city} — "
              f"median ₦{stats.median_ngn:,.0f}/month "
              f"(range ₦{stats.low_ngn:,}–₦{stats.high_ngn:,}, "
              f"{stats.count} report(s))")
    print("\nThis ranking comes from fictional DEMO data. It says "
          "nothing about what any real employer pays.")


def _stats_json(stats: RoleStats) -> dict:
    return {
        "role": stats.role.name,
        "city": stats.role.city,
        "demo": True,
        "count": stats.count,
        "median_ngn": stats.median_ngn,
        "low_ngn": stats.low_ngn,
        "high_ngn": stats.high_ngn,
        "mean_ngn": round(stats.mean_ngn, 2),
        "ask_for_ngn": suggest_ask(stats),
        "reports": [
            {
                "employer": r.employer,
                "salary_ngn": r.salary_ngn,
                "years_experience": r.years_experience,
            }
            for r in stats.reports
        ],
        "findings": stats.findings,
    }


def _offer_json(check: OfferCheck) -> dict:
    data = _stats_json(check.stats)
    data["offer_ngn"] = check.offer_ngn
    data["pct_of_median"] = round(check.pct_of_median, 2)
    data["verdict"] = check.verdict
    data["explanation"] = check.explanation
    return data


def _unknown_role(value: str, city: str | None = None) -> None:
    print(f"\nUnknown role: '{value}'"
          + (f" in {city}" if city else ""))
    print("Known DEMO roles:")
    for role in DEMO_ROLES:
        print(f"  {role.name} — {role.city}")
    print("Or use 'all' to see every role ranked by median.")


def _handle_role(value: str, city: str | None,
                 offer: float | None) -> int:
    if not value:
        print("\nNo role entered.")
        _unknown_role(value, city)
        return 1
    if value.strip().lower() == "all":
        _print_ranked(rank_roles(SESSION_REPORTS))
        return 0
    role = lookup_role(value, city)
    if role is None:
        _unknown_role(value, city)
        return 1
    stats = role_stats(role, SESSION_REPORTS)
    if stats is None:
        _unknown_role(value, city)
        return 1
    _print_stats(stats)
    if offer is not None:
        try:
            check = check_offer(role, offer, SESSION_REPORTS)
        except ValueError as exc:
            print(f"\nCould not check the offer: {exc}")
            return 1
        _print_offer(check)
    return 0


def _prompt_int(prompt: str) -> int:
    while True:
        raw = input(prompt).strip().replace(",", "")
        try:
            return int(raw)
        except ValueError:
            print("  That is not a whole number — try again.")


def _log_a_report() -> None:
    print("\nLog a salary report (DEMO log — this session only).")
    print("Roles:")
    for role in DEMO_ROLES:
        print(f"  {role.name} — {role.city}")
    name = input("\nRole: ").strip()
    city = input("City: ").strip()
    role = lookup_role(name, city)
    if role is None:
        _unknown_role(name, city)
        return
    employer = input("Employer (fictional label, e.g. Demo Bank): ").strip()
    salary = _prompt_int("Monthly salary (₦): ")
    years = _prompt_int("Years of experience: ")
    try:
        entry = log_report(SESSION_REPORTS, role.name, role.city,
                           employer, salary, years)
    except ValueError as exc:
        print(f"\nCould not log the report: {exc}")
        return
    stats = role_stats(role, SESSION_REPORTS)
    print(f"\nLogged: {entry.employer} — ₦{entry.salary_ngn:,}/month, "
          f"{entry.years_experience} yr(s) experience.")
    print(f"{role.name} in {role.city} now has {stats.count} report(s); "
          f"median ₦{stats.median_ngn:,.0f}/month.")
    print("(DEMO log — this entry is not a real salary report and is "
          "kept only for this session.)")


def _check_an_offer() -> None:
    print("\nCheck an offer against the DEMO median.")
    name = input("Role: ").strip()
    city = input("City: ").strip()
    role = lookup_role(name, city)
    if role is None:
        _unknown_role(name, city)
        return
    offer = _prompt_int("Offered monthly salary (₦): ")
    try:
        check = check_offer(role, offer, SESSION_REPORTS)
    except ValueError as exc:
        print(f"\nCould not check the offer: {exc}")
        return
    _print_offer(check)


def _interactive() -> int:
    print("SalaryTruth — what a role actually pays, from anonymised "
          "salary reports (DEMO data).\n")
    while True:
        print("1. View a role's salary stats")
        print("2. View all roles ranked by median")
        print("3. Check an offer against the median")
        print("4. Log a salary report")
        print("5. Quit")
        choice = input("\nChoose 1-5: ").strip()
        if choice == "1":
            value = input("Role (e.g. IT Support Officer): ").strip()
            city = input("City (e.g. Lagos): ").strip()
            _handle_role(value, city or None, None)
        elif choice == "2":
            _print_ranked(rank_roles(SESSION_REPORTS))
        elif choice == "3":
            _check_an_offer()
        elif choice == "4":
            _log_a_report()
        elif choice == "5":
            print("\nGoodbye — remember, every figure here is DEMO data.")
            return 0
        else:
            print("\nPlease choose 1, 2, 3, 4 or 5.")
        print()


def _example() -> None:
    """Show the ranked list, one role detail, and one offer check."""
    _print_ranked(rank_roles(SESSION_REPORTS))
    print("\n--- Single-role detail ---")
    role = lookup_role("IT Support Officer", "Lagos")
    _print_stats(role_stats(role, SESSION_REPORTS))
    print("\n--- Offer check (example) ---")
    _print_offer(check_offer(role, 180000, SESSION_REPORTS))
    print("\n--- Offer check (a fair offer) ---")
    _print_offer(check_offer(role, 210000, SESSION_REPORTS))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check what a role actually pays, from anonymised "
                    "salary reports (DEMO data only). This tool has no "
                    "live data source and says nothing about what any "
                    "real employer pays."
    )
    parser.add_argument("--role",
                        help="Role name, e.g. 'IT Support Officer', "
                             "or 'all'")
    parser.add_argument("--city",
                        help="City to narrow the role to, e.g. Lagos")
    parser.add_argument("--offer", type=float,
                        help="Monthly salary offer in ₦ to check "
                             "against the role's median")
    parser.add_argument("--search",
                        help="Search roles by part of the role name")
    parser.add_argument("--example", action="store_true",
                        help="Show the ranked list, one role detail "
                             "and two offer checks")
    parser.add_argument("--interactive", action="store_true",
                        help="View stats, check offers and log reports "
                             "interactively")
    parser.add_argument("--json", action="store_true",
                        help="Print the report as JSON")
    args = parser.parse_args(argv)

    if args.search is not None:
        found = search_roles(args.search, args.city)
        if args.json:
            print(json.dumps(
                [_stats_json(s) for s in
                 (role_stats(r, SESSION_REPORTS) for r in found)
                 if s is not None],
                indent=2))
            return 0
        if not found:
            print(f"\nNo DEMO roles match '{args.search}'"
                  + (f" in {args.city}" if args.city else "") + ".")
            print("Known DEMO roles:")
            for role in DEMO_ROLES:
                print(f"  {role.name} — {role.city}")
            return 1
        _print_ranked([role_stats(r, SESSION_REPORTS) for r in found])
        return 0

    if args.example:
        if args.json:
            print(json.dumps(
                [_stats_json(s) for s in rank_roles(SESSION_REPORTS)],
                indent=2))
            return 0
        _example()
        return 0

    if args.role:
        if args.json:
            if args.role.strip().lower() == "all":
                print(json.dumps(
                    [_stats_json(s) for s in rank_roles(SESSION_REPORTS)],
                    indent=2))
                return 0
            role = lookup_role(args.role, args.city)
            if role is None:
                _unknown_role(args.role, args.city)
                return 1
            stats = role_stats(role, SESSION_REPORTS)
            if args.offer is not None:
                check = check_offer(role, args.offer, SESSION_REPORTS)
                print(json.dumps(_offer_json(check), indent=2))
            else:
                print(json.dumps(_stats_json(stats), indent=2))
            return 0
        return _handle_role(args.role, args.city, args.offer)

    if args.json:
        # --json with no role: JSON for the ranked list.
        print(json.dumps(
            [_stats_json(s) for s in rank_roles(SESSION_REPORTS)],
            indent=2))
        return 0

    if args.interactive or len(sys.argv) == 1:
        return _interactive()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
