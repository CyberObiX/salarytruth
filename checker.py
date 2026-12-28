"""SalaryTruth — core salary-truth checking from DEMO salary data.

What this tool does:
  1. Holds a built-in DEMO list of fictional roles (~10 roles across
     a few cities) with anonymised salary reports (monthly pay in
     naira) attached to fictional employer names only ("Demo Bank",
     "Demo Telecom", ...). No real company, person or organisation
     is named anywhere.
  2. Summarises each role's reports into salary stats — median,
     low, high and report count — and explains every calculation.
     The median is used instead of the mean because a single
     very high or very low report should not drag the headline
     figure around.
  3. Checks a job offer against the role's median: BELOW MARKET /
     FAIR / ABOVE MARKET, with a stated tolerance of 10% either
     side of the median.
  4. Suggests "what to ask for": the median — never above the top
     of the reported range.
  5. Accepts new salary reports (logged in memory for the
     session) so the stats can be recomputed with extra reports.

What it does NOT do: it has no live data source and never
contacts any employer, job board or salary site. Every role,
employer name, city salary and report below is fictional DEMO
data, invented so the stats and verdict logic can be demonstrated
and tested. Nothing here is real salary data and it must never be
quoted as such. A verdict here says nothing about what any real
employer pays; it only shows how a salary check *would* work from
real, anonymised salary reports, if those reports were collected.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# Thresholds
# ---------------------------------------------------------------------------

# An offer is FAIR when it sits within this tolerance either side of
# the role's median monthly salary: 10% below to 10% above.
#   offer <  90% of median  -> BELOW MARKET
#   offer within 90%-110%   -> FAIR
#   offer > 110% of median  -> ABOVE MARKET
OFFER_TOLERANCE_PCT = 10.0


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class Role:
    """One role in the DEMO data set.

    All fields are invented for demonstration only. Employer names
    in the reports are generic fictional labels ("Demo Bank",
    "Demo Telecom", ...) and do not refer to any real company or
    organisation.
    """

    name: str  # role title, e.g. "IT Support Officer" (DEMO)
    city: str  # city the reports are for, e.g. "Lagos" (DEMO)


@dataclass
class SalaryReport:
    """One anonymised salary report in the DEMO log.

    All fields are invented for demonstration only. The employer
    label is a fictional placeholder; the salary is an invented
    monthly figure in naira. No report refers to a real person or
    a real employer.
    """

    role_name: str  # which DEMO role this report is for
    city: str  # city the report is for (DEMO)
    employer: str  # fictional employer label, e.g. "Demo Bank" (DEMO)
    salary_ngn: int  # monthly salary in naira (DEMO)
    years_experience: int  # years of experience of the reporter (DEMO)


@dataclass
class RoleStats:
    """Salary stats for one DEMO role, from its reports."""

    role: Role
    reports: list[SalaryReport]
    count: int = 0
    median_ngn: float = 0.0
    low_ngn: int = 0
    high_ngn: int = 0
    mean_ngn: float = 0.0
    findings: list[str] = field(default_factory=list)


@dataclass
class OfferCheck:
    """One offer checked against a role's DEMO stats."""

    role: Role
    stats: RoleStats
    offer_ngn: int
    pct_of_median: float  # offer as a percentage of the median
    verdict: str  # BELOW MARKET / FAIR / ABOVE MARKET
    ask_for_ngn: int  # the "what to ask for" suggestion (the median)
    explanation: str


# ---------------------------------------------------------------------------
# DEMO roles (fictional data)
# ---------------------------------------------------------------------------
# *** DEMO DATA — fictional roles and cities for demonstration only. ***
# These roles and cities are real-sounding job titles and Nigerian
# cities, but the salary figures attached to them are invented.
# No real employer is named anywhere in this project.

DEMO_ROLES: list[Role] = [
    Role("IT Support Officer", "Lagos"),
    Role("Cybersecurity Analyst", "Lagos"),
    Role("Network Administrator", "Abuja"),
    Role("Customer Service Representative", "Lagos"),
    Role("Administrative Officer", "Abuja"),
    Role("HR Officer", "Lagos"),
    Role("Data Analyst", "Remote"),
    Role("Software Developer", "Lagos"),
    Role("Field Engineer", "Kano"),
    Role("Virtual Assistant", "Remote"),
]


# ---------------------------------------------------------------------------
# DEMO salary reports (fictional data)
# ---------------------------------------------------------------------------
# *** DEMO DATA — fictional anonymised salary reports for
# demonstration only. ***
# These reports were never submitted by a real person and were never
# paid by a real employer. They were invented so the median, range
# and offer-verdict logic can be demonstrated and tested. No real
# company, person or organisation is named anywhere.

DEMO_REPORTS: list[SalaryReport] = [
    # IT Support Officer — Lagos (6 reports)
    SalaryReport("IT Support Officer", "Lagos", "Demo Bank", 180000, 1),
    SalaryReport("IT Support Officer", "Lagos", "Demo Telecom", 200000, 2),
    SalaryReport("IT Support Officer", "Lagos", "Demo Logistics", 220000, 2),
    SalaryReport("IT Support Officer", "Lagos", "Demo Hospital", 250000, 3),
    SalaryReport("IT Support Officer", "Lagos", "Demo Retail", 180000, 1),
    SalaryReport("IT Support Officer", "Lagos", "Demo NGO", 300000, 4),
    # Cybersecurity Analyst — Lagos (5 reports)
    SalaryReport("Cybersecurity Analyst", "Lagos", "Demo Bank", 350000, 2),
    SalaryReport("Cybersecurity Analyst", "Lagos", "Demo Telecom", 400000, 3),
    SalaryReport("Cybersecurity Analyst", "Lagos", "Demo Fintech", 450000, 3),
    SalaryReport("Cybersecurity Analyst", "Lagos", "Demo NGO", 380000, 2),
    SalaryReport("Cybersecurity Analyst", "Lagos", "Demo Logistics", 500000, 5),
    # Network Administrator — Abuja (4 reports)
    SalaryReport("Network Administrator", "Abuja", "Demo Telecom", 300000, 3),
    SalaryReport("Network Administrator", "Abuja", "Demo Bank", 320000, 4),
    SalaryReport("Network Administrator", "Abuja", "Demo NGO", 280000, 2),
    SalaryReport("Network Administrator", "Abuja", "Demo Hospital", 350000, 5),
    # Customer Service Representative — Lagos (5 reports)
    SalaryReport("Customer Service Representative", "Lagos", "Demo Telecom", 120000, 1),
    SalaryReport("Customer Service Representative", "Lagos", "Demo Retail", 150000, 2),
    SalaryReport("Customer Service Representative", "Lagos", "Demo Bank", 130000, 1),
    SalaryReport("Customer Service Representative", "Lagos", "Demo Logistics", 180000, 3),
    SalaryReport("Customer Service Representative", "Lagos", "Demo Fintech", 150000, 2),
    # Administrative Officer — Abuja (4 reports)
    SalaryReport("Administrative Officer", "Abuja", "Demo NGO", 200000, 2),
    SalaryReport("Administrative Officer", "Abuja", "Demo Hospital", 220000, 3),
    SalaryReport("Administrative Officer", "Abuja", "Demo Bank", 250000, 4),
    SalaryReport("Administrative Officer", "Abuja", "Demo Logistics", 180000, 1),
    # HR Officer — Lagos (5 reports)
    SalaryReport("HR Officer", "Lagos", "Demo Bank", 250000, 2),
    SalaryReport("HR Officer", "Lagos", "Demo Telecom", 280000, 3),
    SalaryReport("HR Officer", "Lagos", "Demo NGO", 300000, 4),
    SalaryReport("HR Officer", "Lagos", "Demo Retail", 260000, 2),
    SalaryReport("HR Officer", "Lagos", "Demo Hospital", 320000, 5),
    # Data Analyst — Remote (4 reports)
    SalaryReport("Data Analyst", "Remote", "Demo Fintech", 400000, 2),
    SalaryReport("Data Analyst", "Remote", "Demo NGO", 450000, 3),
    SalaryReport("Data Analyst", "Remote", "Demo Telecom", 500000, 4),
    SalaryReport("Data Analyst", "Remote", "Demo Bank", 380000, 2),
    # Software Developer — Lagos (5 reports)
    SalaryReport("Software Developer", "Lagos", "Demo Fintech", 500000, 2),
    SalaryReport("Software Developer", "Lagos", "Demo Telecom", 600000, 3),
    SalaryReport("Software Developer", "Lagos", "Demo Bank", 550000, 3),
    SalaryReport("Software Developer", "Lagos", "Demo Logistics", 700000, 5),
    SalaryReport("Software Developer", "Lagos", "Demo NGO", 650000, 4),
    # Field Engineer — Kano (4 reports)
    SalaryReport("Field Engineer", "Kano", "Demo Telecom", 200000, 2),
    SalaryReport("Field Engineer", "Kano", "Demo Logistics", 220000, 3),
    SalaryReport("Field Engineer", "Kano", "Demo Bank", 250000, 4),
    SalaryReport("Field Engineer", "Kano", "Demo NGO", 210000, 2),
    # Virtual Assistant — Remote (4 reports)
    SalaryReport("Virtual Assistant", "Remote", "Demo NGO", 150000, 1),
    SalaryReport("Virtual Assistant", "Remote", "Demo Fintech", 180000, 2),
    SalaryReport("Virtual Assistant", "Remote", "Demo Logistics", 200000, 3),
    SalaryReport("Virtual Assistant", "Remote", "Demo Retail", 160000, 1),
]


# ---------------------------------------------------------------------------
# Lookups
# ---------------------------------------------------------------------------


def list_roles() -> list[str]:
    """Return the role names in the DEMO data set."""
    return [role.name for role in DEMO_ROLES]


def list_cities() -> list[str]:
    """Return the cities in the DEMO data set, in first-seen order."""
    cities: list[str] = []
    for role in DEMO_ROLES:
        if role.city not in cities:
            cities.append(role.city)
    return cities


def lookup_role(name: str | None, city: str | None = None) -> Role | None:
    """Find a DEMO role by name, optionally narrowed to a city.

    Matching is case-insensitive and ignores surrounding whitespace.
    Returns None for empty input or no match — a miss means "not in
    this small DEMO list", not "this role does not exist".
    """
    cleaned = str(name or "").strip().lower()
    if not cleaned:
        return None
    city_cleaned = str(city or "").strip().lower()
    for role in DEMO_ROLES:
        if role.name.lower() != cleaned:
            continue
        if city_cleaned and role.city.lower() != city_cleaned:
            continue
        return role
    return None


def search_roles(query: str | None = None,
                 city: str | None = None) -> list[Role]:
    """Find DEMO roles whose name contains the query, in a city.

    An empty query matches every role; an empty city matches every
    city. Matching is case-insensitive.
    """
    query_cleaned = str(query or "").strip().lower()
    city_cleaned = str(city or "").strip().lower()
    return [
        role for role in DEMO_ROLES
        if (not query_cleaned or query_cleaned in role.name.lower())
        and (not city_cleaned or role.city.lower() == city_cleaned)
    ]


def reports_for_role(role_name: str, city: str | None = None,
                     reports: list[SalaryReport] | None = None
                     ) -> list[SalaryReport]:
    """Return the reports for one role (DEMO log by default)."""
    source = DEMO_REPORTS if reports is None else reports
    return [
        r for r in source
        if r.role_name.lower() == role_name.strip().lower()
        and (city is None or r.city.lower() == city.strip().lower())
    ]


# ---------------------------------------------------------------------------
# Stats — median, low, high, count
# ---------------------------------------------------------------------------


def median(values: list[float]) -> float:
    """The median of a list of numbers.

    How it is calculated: sort the values. With an odd count the
    median is the middle value; with an even count it is the average
    of the two middle values. Raises ValueError for an empty list.
    """
    ordered = sorted(float(v) for v in values)
    n = len(ordered)
    if n == 0:
        raise ValueError("Cannot take the median of an empty list.")
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2.0


def role_stats(role: Role,
               reports: list[SalaryReport] | None = None
               ) -> RoleStats | None:
    """Build the salary stats for one DEMO role.

    Returns None if the role has no reports in the log.
    """
    role_reports = reports_for_role(role.name, role.city, reports)
    if not role_reports:
        return None
    salaries = [r.salary_ngn for r in role_reports]
    med = median(salaries)
    low = min(salaries)
    high = max(salaries)
    mean = sum(salaries) / len(salaries)
    findings = _findings(role, role_reports, med, low, high, mean)
    return RoleStats(
        role=role,
        reports=role_reports,
        count=len(role_reports),
        median_ngn=med,
        low_ngn=low,
        high_ngn=high,
        mean_ngn=mean,
        findings=findings,
    )


def _findings(role: Role, reports: list[SalaryReport], med: float,
              low: int, high: int, mean: float) -> list[str]:
    """Plain-English findings explaining the role's numbers."""
    n = len(reports)
    ordered = sorted(r.salary_ngn for r in reports)
    if n % 2 == 1:
        how = (f"with {n} reports (an odd count) the median is the "
               f"middle value of the sorted salaries")
    else:
        how = (f"with {n} reports (an even count) the median is the "
               f"average of the two middle values of the sorted "
               f"salaries")
    findings = [
        f"{n} anonymised DEMO report(s) for {role.name} in {role.city}: "
        f"salaries sorted are "
        f"{', '.join(f'₦{s:,}' for s in ordered)} (DEMO data).",
        f"The median is ₦{med:,.0f}/month — {how}. The lowest report "
        f"is ₦{low:,}/month and the highest is ₦{high:,}/month, so "
        f"the reported range is ₦{low:,}–₦{high:,}/month (DEMO data).",
        f"The mean (average) is ₦{mean:,.0f}/month. The median is "
        f"used as the headline figure instead of the mean because "
        f"one very high or very low report would drag the mean "
        f"around, while the median stays in the middle of what "
        f"people actually report (DEMO data).",
    ]
    spread = high - low
    if spread >= med:
        findings.append(
            f"The range is wide — ₦{spread:,} from low to high, which "
            f"is as big as the median itself. Pay for this role varies "
            f"a lot between employers in the DEMO data, so treat the "
            f"median as a guide, not a fixed price (DEMO data).")
    else:
        findings.append(
            f"The range is ₦{spread:,} from low to high. Reports for "
            f"this role cluster fairly closely around the median in "
            f"the DEMO data (DEMO data).")
    findings.append(
        "These stats come from fictional DEMO data — they say nothing "
        "about what any real employer pays. A real figure needs many "
        "more reports, from real people, across real employers.")
    return findings


def rank_roles(reports: list[SalaryReport] | None = None
               ) -> list[RoleStats]:
    """Build salary stats for every DEMO role, highest median first.

    Ties are broken by role name so the order is stable.
    """
    stats = [role_stats(role, reports) for role in DEMO_ROLES]
    stats = [s for s in stats if s is not None]
    return sorted(stats, key=lambda s: (-s.median_ngn, s.role.name))


# ---------------------------------------------------------------------------
# Offer verdict — BELOW MARKET / FAIR / ABOVE MARKET
# ---------------------------------------------------------------------------


def verdict_for_offer(offer_ngn: float, median_ngn: float) -> str:
    """Verdict for an offer against a role's median monthly salary.

    FAIR means the offer sits within 10% either side of the median
    (90%–110%). Below 90% is BELOW MARKET; above 110% is ABOVE
    MARKET.
    """
    offer = float(offer_ngn)
    med = float(median_ngn)
    if med <= 0:
        raise ValueError("Median must be positive to check an offer.")
    # Rounded so an offer sitting exactly on the 90% or 110% boundary
    # is FAIR, not pushed over the line by floating-point noise.
    pct = round(offer / med * 100.0, 6)
    if pct < 100.0 - OFFER_TOLERANCE_PCT:
        return "BELOW MARKET"
    if pct > 100.0 + OFFER_TOLERANCE_PCT:
        return "ABOVE MARKET"
    return "FAIR"


def suggest_ask(stats: RoleStats) -> int:
    """What to ask for: the median, never above the top of the range.

    The median can never exceed the highest report, so asking for
    the median is asking for the middle of what is actually
    reported — never above the top of the range. Returns an int
    (whole naira).
    """
    return int(min(stats.median_ngn, stats.high_ngn))


def check_offer(role: Role, offer_ngn: float,
                reports: list[SalaryReport] | None = None
                ) -> OfferCheck | None:
    """Check an offer against a DEMO role's stats.

    Returns None if the role has no reports. Raises ValueError for
    a non-positive offer.
    """
    if float(offer_ngn) <= 0:
        raise ValueError(f"Offer must be positive: {offer_ngn!r}")
    stats = role_stats(role, reports)
    if stats is None:
        return None
    pct = float(offer_ngn) / stats.median_ngn * 100.0
    verdict = verdict_for_offer(offer_ngn, stats.median_ngn)
    ask_for = suggest_ask(stats)
    if verdict == "BELOW MARKET":
        explanation = (
            f"₦{float(offer_ngn):,.0f}/month is {pct:.1f}% of the "
            f"DEMO median of ₦{stats.median_ngn:,.0f}/month for "
            f"{role.name} in {role.city} — more than 10% below it, "
            f"so this offer is BELOW MARKET. The reports run from "
            f"₦{stats.low_ngn:,}/month to ₦{stats.high_ngn:,}/month, "
            f"and asking for the median (₦{ask_for:,}/month) would "
            f"put you in the middle of what is reported (DEMO data).")
    elif verdict == "ABOVE MARKET":
        explanation = (
            f"₦{float(offer_ngn):,.0f}/month is {pct:.1f}% of the "
            f"DEMO median of ₦{stats.median_ngn:,.0f}/month for "
            f"{role.name} in {role.city} — more than 10% above it, "
            f"so this offer is ABOVE MARKET. It is above the middle "
            f"of what is reported (range ₦{stats.low_ngn:,}–"
            f"₦{stats.high_ngn:,}/month), but still within the "
            f"reported range, so it is not an unrealistic figure "
            f"(DEMO data).")
    else:
        explanation = (
            f"₦{float(offer_ngn):,.0f}/month is {pct:.1f}% of the "
            f"DEMO median of ₦{stats.median_ngn:,.0f}/month for "
            f"{role.name} in {role.city} — within 10% of the median, "
            f"so this offer is FAIR. It sits in the middle of the "
            f"reported range (₦{stats.low_ngn:,}–₦{stats.high_ngn:,}/"
            f"month). Asking for the median (₦{ask_for:,}/month) "
            f"would keep you at the middle of what is reported "
            f"(DEMO data).")
    return OfferCheck(
        role=role,
        stats=stats,
        offer_ngn=int(offer_ngn),
        pct_of_median=pct,
        verdict=verdict,
        ask_for_ngn=ask_for,
        explanation=explanation,
    )


# ---------------------------------------------------------------------------
# Logging a new report (in-memory, for the session)
# ---------------------------------------------------------------------------


def log_report(reports: list[SalaryReport], role_name: str, city: str,
               employer: str, salary_ngn: int,
               years_experience: int) -> SalaryReport:
    """Append a new salary report to a log list and return it.

    Raises ValueError for an unknown role, a blank employer, a
    non-positive salary, or a negative years-of-experience figure.
    """
    role = lookup_role(role_name, city)
    if role is None:
        raise ValueError(f"Unknown role: {role_name!r} in {city!r}")
    employer = str(employer or "").strip()
    if not employer:
        raise ValueError("Employer must not be blank.")
    if int(salary_ngn) <= 0:
        raise ValueError(f"Salary must be positive: {salary_ngn!r}")
    if int(years_experience) < 0:
        raise ValueError(
            f"Years of experience cannot be negative: "
            f"{years_experience!r}")
    entry = SalaryReport(
        role_name=role.name,
        city=role.city,
        employer=employer,
        salary_ngn=int(salary_ngn),
        years_experience=int(years_experience),
    )
    reports.append(entry)
    return entry
