"""Web UI for SalaryTruth (standard library only).

Run:
    python app.py            # serves on http://127.0.0.1:8025
    python app.py --port 8080

Everything runs locally; nothing you enter is sent anywhere. All
roles, cities, employers and salary figures are fictional DEMO
data — this tool has no live data source and says nothing about
what any real employer pays. Reports logged through the form are
kept in memory for this session only.
"""

from __future__ import annotations

import argparse
import html
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from checker import (
    DEMO_REPORTS,
    DEMO_ROLES,
    check_offer,
    log_report,
    lookup_role,
    rank_roles,
    role_stats,
    search_roles,
    suggest_ask,
)

# A session copy of the DEMO log; the form appends to this, never to
# the built-in DEMO data itself.
SESSION_REPORTS = list(DEMO_REPORTS)

FORM_HTML = """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>SalaryTruth — what a role actually pays</title>
<style>
body {{ font-family: sans-serif; max-width: 760px; margin: 2em auto; padding: 0 1em; }}
label {{ display: block; margin-top: 1em; font-weight: bold; }}
select, input[type=text], input[type=number] {{ width: 100%; padding: 0.5em; margin-top: 0.25em; }}
button {{ margin-top: 1em; padding: 0.6em 1.2em; font-size: 1em; }}
li {{ margin-bottom: 0.5em; }}
.demo {{ background: #fff3cd; border: 1px solid #e6c200; padding: 0.75em; }}
table {{ border-collapse: collapse; width: 100%; margin-top: 1em; }}
th, td {{ border: 1px solid #999; padding: 0.4em 0.6em; text-align: left; }}
th {{ background: #eee; }}
.verdict-below {{ color: #b3261e; font-weight: bold; }}
.verdict-fair {{ color: #2a7f2a; font-weight: bold; }}
.verdict-above {{ color: #2a7f2a; font-weight: bold; }}
</style></head>
<body>
<h1>SalaryTruth</h1>
<p>Nobody knows what a role actually pays, so employers lowball
and candidates guess. SalaryTruth collects anonymised salary
reports by role, company and city and shows the median, the
range and what an offer is worth against the median — so you can
walk into a negotiation knowing the number.</p>
<p class="demo"><b>DEMO DATA:</b> every role, city, employer name
and salary figure below is fictional, invented for demonstration
only. This tool has <b>no live data source</b>, uses no real
salary data, and says <b>nothing</b> about what any real employer
pays. No real company, person or organisation is named anywhere
— the employers are generic "Demo Bank", "Demo Telecom" and so
on. It only shows how a salary check <i>would</i> work from real,
anonymised salary reports. Never quote these figures as real
salary data.</p>
<p><a href="/">All roles — ranked by median</a></p>
<form method="get" action="/">
  <label>Search by role
    <input type="text" name="q" placeholder="e.g. support"
           value="{q}"></label>
  <label>City
    <select name="city">
      <option value="">All cities</option>
      {city_options}
    </select></label>
  <button type="submit">Search</button>
</form>
{result}
<hr>
<h2>Check an offer (DEMO data)</h2>
<p>Enter an offer and see it judged against the role's DEMO
median: BELOW MARKET (more than 10% below the median), FAIR
(within 10% either side) or ABOVE MARKET (more than 10% above).
Nothing is sent anywhere.</p>
<form method="post" action="/offer">
  <label>Role
    <select name="role">
      {role_options}
    </select></label>
  <label>Offered monthly salary (₦)
    <input type="number" step="1" min="1" name="offer" required></label>
  <button type="submit">Check offer</button>
</form>
<hr>
<h2>Log a salary report (DEMO log — this session only)</h2>
<p>Add an anonymised report and watch the role's median move.
Nothing is sent anywhere; the entry lives only in this server's
memory until it stops.</p>
<form method="post" action="/report">
  <label>Role
    <select name="role">
      {role_options}
    </select></label>
  <label>Employer (fictional label, e.g. Demo Bank)
    <input type="text" name="employer" placeholder="e.g. Demo Bank"></label>
  <label>Monthly salary (₦)
    <input type="number" step="1" min="1" name="salary" required></label>
  <label>Years of experience
    <input type="number" step="1" min="0" name="years" required></label>
  <button type="submit">Log report</button>
</form>
</body></html>
"""

RANKED_HTML = """<h2>Median monthly salary by role — highest first
(DEMO data)</h2>
<table>
<tr><th>#</th><th>Role</th><th>City</th><th>Median</th>
<th>Range</th><th>Reports</th></tr>
{rows}
</table>
<ul>{links}</ul>
"""

DETAIL_HTML = """<h2>{name} — {city} (DEMO data)</h2>
<p>Median: <b>₦{median:,.0f}/month</b> &middot; Range:
₦{low:,}/month — ₦{high:,}/month &middot; Mean:
₦{mean:,.0f}/month (shown for comparison; the median is the
headline figure) &middot; {n} anonymised DEMO report(s)</p>
<p>What to ask for: <b>₦{ask_for:,}/month</b> — the median, never
above the top of the reported range.</p>
<h3>Reports</h3>
<table>
<tr><th>Employer</th><th>Monthly salary</th>
<th>Years of experience</th></tr>
{report_rows}
</table>
<h3>How the numbers are worked out</h3>
<ul>{findings}</ul>
"""

OFFER_HTML = """<h2>Offer check — {name} in {city} (DEMO data)</h2>
<p>Offer: ₦{offer:,}/month — {pct:.1f}% of the DEMO median
(₦{median:,.0f}/month)</p>
<p class="verdict-{verdict_class}">Verdict: {verdict}</p>
<p>What to ask for: <b>₦{ask_for:,}/month</b> (the median)</p>
<p>Reported range: ₦{low:,}/month — ₦{high:,}/month
({n} DEMO report(s))</p>
<p>{explanation}</p>
<p><a href="/?role={role_q}&amp;city={city_q}">See the full stats for
{name}</a></p>
"""

LOGGED_HTML = """<h2>Report logged (DEMO log — this session only)</h2>
<p>{employer}: ₦{salary:,}/month, {years} yr(s) experience.
{name} in {city} now has {n} report(s); median
₦{median:,.0f}/month.</p>
<p><a href="/?role={role_q}&amp;city={city_q}">See the updated stats
for {name}</a></p>
"""

UNKNOWN_HTML = """<p><b>Unknown role:</b> {value}</p>
<p>Pick a role from the list above.</p>
"""


def _verdict_class(verdict: str) -> str:
    if verdict == "BELOW MARKET":
        return "below"
    if verdict == "FAIR":
        return "fair"
    return "above"


def _role_options(selected: str = "") -> str:
    rows = []
    for role in DEMO_ROLES:
        key = f"{role.name}|{role.city}"
        sel = " selected" if key == selected else ""
        rows.append(
            f'<option value="{html.escape(key)}"{sel}>'
            f"{html.escape(role.name)} — {html.escape(role.city)}"
            "</option>"
        )
    return "\n".join(rows)


def _city_options(selected: str = "") -> str:
    cities: list[str] = []
    for role in DEMO_ROLES:
        if role.city not in cities:
            cities.append(role.city)
    return "\n".join(
        f'<option value="{html.escape(c)}"'
        f"{' selected' if c == selected else ''}>"
        f"{html.escape(c)}</option>"
        for c in cities
    )


def _render_ranked(stats_list) -> str:
    rows = "".join(
        f"<tr><td>{i}</td>"
        f"<td>{html.escape(s.role.name)}</td>"
        f"<td>{html.escape(s.role.city)}</td>"
        f"<td>₦{s.median_ngn:,.0f}/month</td>"
        f"<td>₦{s.low_ngn:,}–₦{s.high_ngn:,}</td>"
        f"<td>{s.count}</td></tr>"
        for i, s in enumerate(stats_list, start=1)
    )
    links = "".join(
        f'<li><a href="/?role={urllib.parse.quote(s.role.name)}'
        f'&amp;city={urllib.parse.quote(s.role.city)}">'
        f"{html.escape(s.role.name)} — {html.escape(s.role.city)} "
        f"(median ₦{s.median_ngn:,.0f}/month)</a></li>"
        for s in stats_list
    )
    return RANKED_HTML.format(rows=rows, links=links)


def _render_detail(stats) -> str:
    role = stats.role
    report_rows = "".join(
        f"<tr><td>{html.escape(r.employer)}</td>"
        f"<td>₦{r.salary_ngn:,}/month</td>"
        f"<td>{r.years_experience}</td></tr>"
        for r in stats.reports
    )
    findings = "".join(
        f"<li>{html.escape(f)}</li>" for f in stats.findings)
    return DETAIL_HTML.format(
        name=html.escape(role.name),
        city=html.escape(role.city),
        median=stats.median_ngn,
        low=stats.low_ngn,
        high=stats.high_ngn,
        mean=stats.mean_ngn,
        n=stats.count,
        ask_for=suggest_ask(stats),
        report_rows=report_rows,
        findings=findings,
    )


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep the console quiet
        pass

    def _send(self, body: str) -> None:
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _page(self, result: str = "", q: str = "",
              city: str = "") -> str:
        return FORM_HTML.format(
            role_options=_role_options(),
            city_options=_city_options(city),
            q=html.escape(q),
            result=result,
        )

    def do_GET(self) -> None:  # noqa: N802 - http.server naming
        query = urllib.parse.parse_qs(
            urllib.parse.urlparse(self.path).query)
        role_name = query.get("role", [""])[0].strip()
        city = query.get("city", [""])[0].strip()
        q = query.get("q", [""])[0].strip()
        if role_name:
            role = lookup_role(role_name, city or None)
            if role is None:
                self._send(self._page(
                    result=UNKNOWN_HTML.format(
                        value=html.escape(role_name)),
                    q=q, city=city))
                return
            stats = role_stats(role, SESSION_REPORTS)
            if stats is None:
                self._send(self._page(
                    result=UNKNOWN_HTML.format(
                        value=html.escape(role_name)),
                    q=q, city=city))
                return
            self._send(self._page(result=_render_detail(stats),
                                  q=q, city=city))
            return
        if q or city:
            found = search_roles(q, city)
            stats_list = [role_stats(r, SESSION_REPORTS) for r in found]
            stats_list = [s for s in stats_list if s is not None]
            if not stats_list:
                self._send(self._page(
                    result="<p><b>No DEMO roles match that search.</b> "
                           "Try a different role or city.</p>",
                    q=q, city=city))
                return
            self._send(self._page(result=_render_ranked(stats_list),
                                  q=q, city=city))
            return
        self._send(self._page(result=_render_ranked(
            rank_roles(SESSION_REPORTS))))

    def do_POST(self) -> None:  # noqa: N802 - http.server naming
        length = int(self.headers.get("Content-Length", 0))
        fields = urllib.parse.parse_qs(
            self.rfile.read(length).decode("utf-8", "replace"))

        def get(name: str) -> str:
            return fields.get(name, [""])[0].strip()

        def get_int(name: str) -> int:
            try:
                return int(get(name).replace(",", ""))
            except ValueError:
                return -1

        path = urllib.parse.urlparse(self.path).path
        role_key = get("role")
        role_name, _, role_city = role_key.partition("|")
        role = lookup_role(role_name, role_city or None)
        if role is None:
            self._send(self._page(
                result=UNKNOWN_HTML.format(
                    value=html.escape(role_key))))
            return

        if path == "/offer":
            offer = get_int("offer")
            try:
                check = check_offer(role, offer, SESSION_REPORTS)
            except ValueError as exc:
                self._send(self._page(
                    result=f"<p><b>Could not check the offer:</b> "
                           f"{html.escape(str(exc))}</p>"))
                return
            if check is None:
                self._send(self._page(
                    result=UNKNOWN_HTML.format(
                        value=html.escape(role_key))))
                return
            result = OFFER_HTML.format(
                name=html.escape(role.name),
                city=html.escape(role.city),
                offer=check.offer_ngn,
                pct=check.pct_of_median,
                median=check.stats.median_ngn,
                verdict=html.escape(check.verdict),
                verdict_class=_verdict_class(check.verdict),
                ask_for=check.ask_for_ngn,
                low=check.stats.low_ngn,
                high=check.stats.high_ngn,
                n=check.stats.count,
                explanation=html.escape(check.explanation),
                role_q=urllib.parse.quote(role.name),
                city_q=urllib.parse.quote(role.city),
            )
            self._send(self._page(result=result))
            return

        if path == "/report":
            employer = get("employer")
            salary = get_int("salary")
            years = get_int("years")
            try:
                entry = log_report(SESSION_REPORTS, role.name,
                                   role.city, employer, salary, years)
            except ValueError as exc:
                self._send(self._page(
                    result=f"<p><b>Could not log the report:</b> "
                           f"{html.escape(str(exc))}</p>"))
                return
            stats = role_stats(role, SESSION_REPORTS)
            result = LOGGED_HTML.format(
                employer=html.escape(entry.employer),
                salary=entry.salary_ngn,
                years=entry.years_experience,
                name=html.escape(role.name),
                city=html.escape(role.city),
                n=stats.count,
                median=stats.median_ngn,
                role_q=urllib.parse.quote(role.name),
                city_q=urllib.parse.quote(role.city),
            )
            self._send(self._page(result=result + _render_detail(stats)))
            return

        self._send(self._page(result="<p>Unknown form.</p>"))


def main() -> None:
    parser = argparse.ArgumentParser(description="SalaryTruth web UI")
    parser.add_argument("--port", type=int, default=8025)
    parser.add_argument("--host", default="127.0.0.1")
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"Serving on http://{args.host}:{args.port} — press Ctrl+C to stop")
    server.serve_forever()


if __name__ == "__main__":
    main()
