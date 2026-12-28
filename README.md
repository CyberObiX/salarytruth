# SalaryTruth

A small tool that shows what a role actually pays — from
anonymised salary reports by role, company and city — so a job
seeker can check an offer against the market median instead of
guessing, and a recruiter can see what a role really pays before
making an offer.

## The problem

Nobody knows what a role actually pays, so employers lowball
and candidates guess. A job seeker is told "₦180,000 a month"
and has no way of knowing whether that is the going rate, a
lowball or a generous offer — and the employer making the offer
often does not know either. The truth is visible in the salary
reports: collect enough anonymised reports for a role in a city,
take the median, and an offer can be judged against it.

This tool does exactly that: median, low, high and report count
per role, an offer verdict (BELOW MARKET / FAIR / ABOVE MARKET
against the median, with a stated 10% tolerance), and a "what to
ask for" suggestion — the median, never above the top of the
reported range.

## What it checks

| Check | Why it matters |
| --- | --- |
| Median monthly salary per role and city | The middle of what is actually reported — the headline figure a candidate or recruiter can use |
| Low and high (reported range) | Shows how wide pay varies for the same role |
| Report count | A median from 4 reports is a hint; a median from 400 is a fact — the count tells you which you are looking at |
| Mean (shown for comparison) | The mean is shown so you can see why the median is used instead: one very high or very low report drags the mean around, while the median stays in the middle |
| Offer verdict | **BELOW MARKET** (offer more than 10% below the median), **FAIR** (within 10% either side of the median), **ABOVE MARKET** (more than 10% above the median) |
| What to ask for | The median — never above the top of the reported range |

A verdict of BELOW MARKET means "this offer is more than 10%
below the middle of what is reported — negotiate up to the
median". A verdict of FAIR means the offer sits in the middle of
what is reported. Neither verdict is a guarantee about a real
job — pay also depends on experience, the employer, benefits and
the city, and none of those are priced in here beyond the
reports themselves.

## Install

No dependencies — Python 3.10+ standard library only.

```bash
git clone https://github.com/CyberObiX/salarytruth.git
cd salarytruth
```

## Run

**Command line — the built-in example (ranked list, one role
detail, two offer checks):**

```bash
python cli.py --example
```

**Command line — one role, by name and city:**

```bash
python cli.py --role "IT Support Officer" --city Lagos
```

**Command line — check an offer against the median:**

```bash
python cli.py --role "IT Support Officer" --city Lagos --offer 180000
```

**Command line — all roles, ranked by median:**

```bash
python cli.py --role all
```

**Command line — search roles by name or city:**

```bash
python cli.py --search analyst
python cli.py --search support --city Lagos
```

**Command line — interactive (view stats, check offers, log a
report):**

```bash
python cli.py
```

**Command line — JSON output:**

```bash
python cli.py --role "IT Support Officer" --city Lagos --offer 180000 --json
python cli.py --example --json
```

**Web UI:**

```bash
python app.py
# open http://127.0.0.1:8025
```

The web UI shows every role ranked by median, a search by role
and city, a per-role detail page with the full report list, an
offer-check form and a log-a-report form. Reports logged through
the CLI or the web form are kept in memory for that session
only; the built-in DEMO log is never changed.

## Example

```bash
$ python cli.py --example

SalaryTruth — median monthly salary by role (DEMO data)
============================================================
1. Software Developer — Lagos — median ₦600,000/month (range ₦500,000–₦700,000, 5 report(s))
2. Data Analyst — Remote — median ₦425,000/month (range ₦380,000–₦500,000, 4 report(s))
3. Cybersecurity Analyst — Lagos — median ₦400,000/month (range ₦350,000–₦500,000, 5 report(s))
4. Network Administrator — Abuja — median ₦310,000/month (range ₦280,000–₦350,000, 4 report(s))
5. HR Officer — Lagos — median ₦280,000/month (range ₦250,000–₦320,000, 5 report(s))
6. Field Engineer — Kano — median ₦215,000/month (range ₦200,000–₦250,000, 4 report(s))
7. Administrative Officer — Abuja — median ₦210,000/month (range ₦180,000–₦250,000, 4 report(s))
8. IT Support Officer — Lagos — median ₦210,000/month (range ₦180,000–₦300,000, 6 report(s))
9. Virtual Assistant — Remote — median ₦170,000/month (range ₦150,000–₦200,000, 4 report(s))
10. Customer Service Representative — Lagos — median ₦150,000/month (range ₦120,000–₦180,000, 5 report(s))

This ranking comes from fictional DEMO data. It says nothing about what any real employer pays.
```

One role in detail:

```bash
$ python cli.py --role "IT Support Officer" --city Lagos

IT Support Officer — Lagos — DEMO data
Reports: 6 anonymised DEMO report(s)
Median: ₦210,000/month
Range:  ₦180,000/month (low) — ₦300,000/month (high)
Mean:   ₦221,667/month (shown for comparison; the median is the headline figure)
What to ask for: ₦210,000/month (the median — never above the top of the range)
============================================================
Reports:
  Demo Bank — ₦180,000/month — 1 yr(s) experience
  Demo Telecom — ₦200,000/month — 2 yr(s) experience
  Demo Logistics — ₦220,000/month — 2 yr(s) experience
  Demo Hospital — ₦250,000/month — 3 yr(s) experience
  Demo Retail — ₦180,000/month — 1 yr(s) experience
  Demo NGO — ₦300,000/month — 4 yr(s) experience

How the numbers are worked out:
  - 6 anonymised DEMO report(s) for IT Support Officer in Lagos: salaries sorted are ₦180,000, ₦180,000, ₦200,000, ₦220,000, ₦250,000, ₦300,000 (DEMO data).
  - The median is ₦210,000/month — with 6 reports (an even count) the median is the average of the two middle values of the sorted salaries. The lowest report is ₦180,000/month and the highest is ₦300,000/month, so the reported range is ₦180,000–₦300,000/month (DEMO data).
  - The mean (average) is ₦221,667/month. The median is used as the headline figure instead of the mean because one very high or very low report would drag the mean around, while the median stays in the middle of what people actually report (DEMO data).
  - The range is ₦120,000 from low to high. Reports for this role cluster fairly closely around the median in the DEMO data (DEMO data).
  - These stats come from fictional DEMO data — they say nothing about what any real employer pays. A real figure needs many more reports, from real people, across real employers.
```

And an offer check:

```bash
$ python cli.py --role "IT Support Officer" --city Lagos --offer 180000

Offer check — IT Support Officer in Lagos (DEMO data)
Offer: ₦180,000/month — 85.7% of the DEMO median (₦210,000/month)
Verdict: BELOW MARKET
What to ask for: ₦210,000/month (the median)
Reported range: ₦180,000/month — ₦300,000/month (6 DEMO report(s))

₦180,000/month is 85.7% of the DEMO median of ₦210,000/month for IT Support Officer in Lagos — more than 10% below it, so this offer is BELOW MARKET. The reports run from ₦180,000/month to ₦300,000/month, and asking for the median (₦210,000/month) would put you in the middle of what is reported (DEMO data).
```

All roles, cities, employers and salary figures in the examples
are fictional DEMO data. No real company, person or organisation
is named.

## Project structure

```
salarytruth/
├── checker.py             # truth engine (all logic lives here)
├── cli.py                 # command-line interface
├── app.py                 # web UI (stdlib http.server, port 8025)
├── tests/
│   └── test_checker.py
├── requirements.txt       # empty — standard library only
├── LICENSE
└── README.md
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## What this cannot do

- **Demo data only.** Every role, city, employer name and salary
  figure in this project was invented for demonstration. The ten
  roles and 46 reports do not exist, and no real company, person
  or organisation is named anywhere — the employers are generic
  "Demo Bank", "Demo Telecom", "Demo Logistics" and so on.
- **There is no live data source.** No public feed publishes
  real, anonymised salary data by role, company and city, so this
  tool cannot look up what any real role pays anywhere. It only
  works from the numbers already in its log — the built-in DEMO
  log, or reports you type in yourself.
- **It must never be quoted as real salary data.** The figures
  here are invented. Do not cite them in a negotiation, a job
  advert, a report or anywhere else as if they described real
  pay. A real salary figure needs many more reports, from real
  people, across real employers, collected honestly and kept
  anonymous.
- **It cannot prove what a real employer pays.** A verdict of
  BELOW MARKET here is a verdict about fictional DEMO numbers. A
  real verdict needs a real log — many reports, many employers,
  many experience levels — and even then it describes the middle
  of those reports, not a fixed price for the role.
- **It cannot tell you what to accept.** The median is a guide,
  not an instruction. Experience, benefits, location, job
  security and the employer's whole package matter too, and none
  of those are priced in here beyond the reports themselves.
- **It cannot name a real employer.** The employer labels are
  fictional placeholders. This tool accuses no real organisation
  of underpaying anyone and makes no claim about any real
  entity's pay.

## Notes and limits

- The offer tolerance is fixed at 10% either side of the median:
  FAIR at 90%–110% of the median, BELOW MARKET under 90%, ABOVE
  MARKET over 110%. It is a demonstration of how such a check
  could be built, not a calibrated model.
- The DEMO log is small on purpose: 46 reports across 10 roles
  and 4 cities (Lagos, Abuja, Kano, Remote). A real salary
  truth-check needs a far larger log before any figure means
  anything.
- Reports logged through the CLI or the web UI live only for
  that session. Restart the program and the log is back to the
  built-in DEMO entries.
- Everything runs locally. Nothing you enter is sent anywhere.

## License

MIT — see [LICENSE](LICENSE).
