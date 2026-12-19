"""Measure candidate leagues on the Ticketmaster Discovery API (DECISIONS 0022).

Run only by .github/workflows/measure-leagues.yml (workflow_dispatch). It
answers one question before a league is added to config.LEAGUES: how many
upcoming events would the site really list for it? So it uses the site's own
fetch and attribution code, unchanged: build._search_team (the keyword
search, every page, de-duplicated), normalize.team_is_participant_as_any
(the participant check, DECISIONS 0009), normalize.normalize_event (drops an
event with no id or date) and site_data.tracked_team_is_home.

It writes counts only: no event name, id, URL, venue or price leaves this
module, and an error is recorded as "failed", never as a number. A team that
was not measured (failed, over the request cap, or no confirmed team name) is
shown as not measured, never as 0 events (absence is not a value).

The SEC was added to config.LEAGUES on 2026-11-02 (DECISIONS 0023) and the
Big 12 on 2026-12-19 (DECISIONS 0051); each candidate is now that league, so
a run re-measures exactly what the nightly build fetches. The other candidate rosters below were read on 2026-11-02. The college keywords
follow the Big Ten pattern ("<School> <Mascot> Womens Basketball", with a
"<School> women's basketball" title name, DECISIONS 0010). They were NOT
checked against Ticketmaster's artist pages first, so a team with 0 events
returned may mean a wrong keyword, not missing inventory.

The college league keywords count tournament sessions, which name no home
team, so a team search never finds them (DECISIONS 0032). The tournament
names are guesses, not read from Ticketmaster; a run's counts show whether
they match anything.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from .build import _search_team, attribute_games
from .config import COLLEGE_DIRECTION_PREFIXES, KANSAS_IS_NOT, League, Team, _college_team, league_by_slug
from .normalize import Game, event_names_team, normalize_event
from .site_data import tracked_team_is_home
from .ticketmaster import DiscoveryClient, TicketmasterFetchError

# The Discovery API allows 5000 requests a day (docs/LICENSES-AND-ATTRIBUTION.md
# §2), shared with the nightly build. A full run of every candidate needs
# roughly 100 to 300; this cap keeps a run from ever eating the nightly
# build's share. Teams past the cap are reported as not measured.
MAX_REQUESTS = 1500

FAILED = "failed"
OVER_CAP = "skipped: request cap reached"

# A "<School> women's basketball" title name is a plain substring of the same
# name with a direction in front ("Kentucky" in "Northern Kentucky"), so the
# phrase check would accept the other school's games. config's
# COLLEGE_DIRECTION_PREFIXES (used through config._college_team) removes
# them, the same list the tracked conferences use; this module used to keep
# its own copy, which lacked "Middle" and "Southeast" (Middle Tennessee,
# Southeast Missouri). Collisions that are not a direction:
# "kansas women s basketball" is inside "arkansas women s basketball".
_EXTRA_COLLISIONS: dict[str, tuple[str, ...]] = {
    "Kansas": KANSAS_IS_NOT,
}


ASU_SLUG = "arizona-state-sun-devils-womens-basketball"
ASU_PROBE_NAME = "Sun Devil Women's Basketball"


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


@dataclass(frozen=True)
class _Probe:
    """More Ticketmaster names to try for one school (DECISIONS 0028), the
    way the SEC branch probed Georgia and Tennessee. Each search name is one
    more request (more if it pages). None of these was read from a
    Ticketmaster artist page: they are guesses for a run to confirm or rule
    out, and a name that returns nothing costs one request and changes no
    other count."""

    search_names: tuple[str, ...] = ()
    other_mascots: tuple[str, ...] = ()


def _college_teams(schools: dict[str, str], probes: dict[str, _Probe] | None = None) -> tuple[Team, ...]:
    """{school: mascot} -> teams named the Big Ten way, by config's own
    _college_team, with any probe names for a school added."""
    probes = probes or {}
    unknown = set(probes) - set(schools)
    if unknown:
        raise ValueError(f"probe for a school not in the roster: {', '.join(sorted(unknown))}")
    teams = []
    for school, mascot in schools.items():
        probe = probes.get(school, _Probe())
        team = _college_team(
            _slug(f"{school} {mascot} Womens Basketball"),
            school,
            mascot,
            search_names=probe.search_names,
            other_mascots=probe.other_mascots,
        )
        teams.append(replace(team, not_this_team=team.not_this_team + _EXTRA_COLLISIONS.get(school, ())))
    return tuple(teams)


def _softball_teams(league_slug: str, without: frozenset[str]) -> tuple[Team, ...]:
    """A tracked basketball conference's schools as softball teams: keyword
    "<School> <Mascot> Softball", title "<School> softball", matched by name
    only (school is left unset: normalize.side_names_college_team is a
    basketball rule). `without`: schools with no softball team."""
    teams = []
    for bb in league_by_slug(league_slug).teams:
        school = bb.school
        if school is None or school in without:
            continue
        name = f"{school} {bb.mascots[0]} Softball"
        teams.append(
            Team(
                slug=_slug(name),
                name=name,
                not_this_team=tuple(f"{d} {school} softball" for d in COLLEGE_DIRECTION_PREFIXES),
                title_name=f"{school} softball",
            )
        )
    return tuple(teams)


def _pro_teams(*names: str) -> tuple[Team, ...]:
    return tuple(Team(slug=_slug(n), name=n) for n in names)


@dataclass(frozen=True)
class Candidate:
    """A league that might be added. `league` holds its teams in the same
    shape config.LEAGUES does, so the site's own code can be run on them."""

    league: League
    # Also searched as a keyword, to count events that name the league but
    # no team (a touring event, a tournament). None: not searched.
    league_keyword: str | None = None
    # False: the teams are not searched; they are only matched against the
    # league keyword's events (a tournament run that costs only its keyword's
    # requests, DECISIONS 0032).
    search_teams: bool = True
    # Teams that could not be measured, and why: {team: reason}.
    unmeasured_teams: dict[str, str] = field(default_factory=dict)
    source: str = ""
    # False: run only when named, never by "all" (a sport out of season,
    # whose requests would measure nothing yet).
    in_all: bool = True
    # {team slug: the city its home arena is in}. For these teams a run also
    # counts the home games whose venue is in that city, a check on the home
    # flag that writes a number, never the venue.
    home_cities: dict[str, str] = field(default_factory=dict)


def _league(slug: str, name: str, teams: tuple[Team, ...]) -> League:
    return League(slug=slug, name=name, country_codes=("US",), teams=teams)


CANDIDATES: tuple[Candidate, ...] = (
    # The SEC as config.LEAGUES ships it, so a run measures exactly what the
    # nightly build would fetch (DECISIONS 0023).
    Candidate(
        league_by_slug("ncaaw-sec"),
        source="The SEC as tracked in config.LEAGUES (16 schools, 2026-27).",
        league_keyword="SEC Women's Basketball Tournament",
    ),
    # The Big Ten as config.LEAGUES ships it, to re-measure a change to how
    # games are attributed to teams.
    Candidate(
        league_by_slug("ncaaw-big-ten"),
        source="The Big Ten as tracked in config.LEAGUES (18 schools, 2026-27).",
        league_keyword="Big Ten Women's Basketball Tournament",
    ),
    Candidate(
        _league(
            "ncaaw-acc",
            "NCAA Women's Basketball (ACC)",
            _college_teams(
                {
                    "Boston College": "Eagles",
                    "California": "Golden Bears",
                    "Clemson": "Tigers",
                    "Duke": "Blue Devils",
                    "Florida State": "Seminoles",
                    "Georgia Tech": "Yellow Jackets",
                    "Louisville": "Cardinals",
                    "Miami": "Hurricanes",
                    "NC State": "Wolfpack",
                    "North Carolina": "Tar Heels",
                    "Notre Dame": "Fighting Irish",
                    "Pittsburgh": "Panthers",
                    "SMU": "Mustangs",
                    "Stanford": "Cardinal",
                    "Syracuse": "Orange",
                    "Virginia": "Cavaliers",
                    "Virginia Tech": "Hokies",
                    "Wake Forest": "Demon Deacons",
                },
                {
                    # 2026-11-03: Clemson returned 22 events, none attributed.
                    "Clemson": _Probe(("Clemson Women's Basketball",)),
                    "Miami": _Probe(("Miami Women's Basketball",)),
                },
            ),
        ),
        source="ACC membership for 2026-27 (18 schools).",
        league_keyword="ACC Women's Basketball Tournament",
    ),
    # The Big 12 as config.LEAGUES ships it (DECISIONS 0051). Before it was
    # added, the 2026-12-19 run of the candidate roster with seven probe
    # names (run 50507615891) counted 124 upcoming events, all 16 teams with
    # at least one and 12 with home games.
    Candidate(
        league_by_slug("ncaaw-big-12"),
        source="The Big 12 as tracked in config.LEAGUES (16 schools, 2026-27).",
        league_keyword="Big 12 Women's Basketball Championship",
    ),
    # Arizona State with one more name (2026-12-19, DECISIONS 0051 amended):
    # sundevils.com's single-game button goes to a ticketmaster.com page
    # that lists its home games as "Sun Devil Women's Basketball v <team>",
    # which the keyword does not return. The rest of the Big 12 is searched
    # too, so attribution runs as the nightly build would. Named only.
    Candidate(
        _league(
            "ncaaw-big-12-asu-probe",
            "NCAA Women's Basketball (Big 12), Arizona State probe",
            tuple(
                replace(t, search_names=(*t.search_names, ASU_PROBE_NAME)) if t.slug == ASU_SLUG else t
                for t in league_by_slug("ncaaw-big-12").teams
            ),
        ),
        source="The Big 12 as tracked, with Arizona State also searched as " + repr(ASU_PROBE_NAME) + ".",
        in_all=False,
        home_cities={ASU_SLUG: "Tempe"},
    ),
    Candidate(
        _league(
            "ncaaw-big-east",
            "NCAA Women's Basketball (Big East)",
            _college_teams(
                {
                    "Butler": "Bulldogs",
                    "Creighton": "Bluejays",
                    "DePaul": "Blue Demons",
                    "Georgetown": "Hoyas",
                    "Marquette": "Golden Eagles",
                    "Providence": "Friars",
                    "St. John's": "Red Storm",
                    "Seton Hall": "Pirates",
                    "UConn": "Huskies",
                    "Villanova": "Wildcats",
                    "Xavier": "Musketeers",
                },
                # 2026-11-03: these three returned events, none attributed.
                {
                    "Butler": _Probe(("Butler Women's Basketball",)),
                    "Providence": _Probe(("Providence Women's Basketball",)),
                    "St. John's": _Probe(("St. John's Women's Basketball",)),
                },
            ),
        ),
        source="Big East membership for 2026-27 (11 schools).",
        league_keyword="Big East Women's Basketball Tournament",
    ),
    # NCAA tournament sessions (first and second rounds at campus arenas),
    # matched against the tracked schools: an attributed session is one a
    # team page could show as a home game (winter plan W3). Keyword only.
    Candidate(
        _league(
            "ncaaw-ncaa-tournament",
            "NCAA Women's Basketball Championship",
            league_by_slug("ncaaw-big-ten").teams + league_by_slug("ncaaw-sec").teams,
        ),
        league_keyword="NCAA Women's Basketball Championship",
        search_teams=False,
        source="The tracked Big Ten and SEC schools (34), matched only; no team search.",
    ),
    Candidate(
        _league(
            "mlv",
            "Major League Volleyball",
            _pro_teams(
                "Atlanta Vibe",
                "Columbus Fury",
                "Dallas Pulse",
                "Grand Rapids Rise",
                "Indy Ignite",
                "Omaha Supernovas",
                "Orlando Valkyries",
                "Vegas Thrill",
            ),
        ),
        league_keyword="Major League Volleyball",
        unmeasured_teams={
            "Los Angeles": "2027 expansion team; no confirmed team name found on 2026-11-02",
            "Minnesota": "2027 expansion team; no confirmed team name found on 2026-11-02",
            "Northern California": "2027 expansion team; no confirmed team name found on 2026-11-02",
            "Washington, DC": "2027 expansion team; no confirmed team name found on 2026-11-02",
        },
        source="MLV 2027 conference alignment (mlvb.com, 2026-08): 12 markets.",
    ),
    Candidate(
        _league(
            "unrivaled",
            "Unrivaled",
            _pro_teams(
                "Breeze BC", "Hive BC", "Laces BC", "Lunar Owls BC", "Mist BC", "Phantom BC", "Rose BC", "Vinyl BC"
            ),
        ),
        league_keyword="Unrivaled",
        source="The eight 2026 clubs; the 2027 rosters were not yet announced on 2026-11-02.",
    ),
    Candidate(
        _league(
            "lovb",
            "LOVB Pro",
            _pro_teams(
                "LOVB Atlanta",
                "LOVB Austin",
                "LOVB Houston",
                "LOVB Madison",
                "LOVB Nebraska",
                "LOVB Salt Lake",
                "LOVB Los Angeles",
                "LOVB Minnesota",
                "LOVB San Francisco",
                "LOVB Miami",
            ),
        ),
        league_keyword="LOVB",
        source="Six 2026 teams plus the four announced for 2027 (lovb.com news).",
    ),
    # College softball, measured only when named (in_all=False): the season
    # opens in February, so a run before about 2027-01-15 would mostly
    # measure schedules not yet listed. The keywords follow the basketball
    # pattern with "Softball" and were not checked against Ticketmaster.
    Candidate(
        _league("ncaaw-softball-sec", "NCAA Softball (SEC)", _softball_teams("ncaaw-sec", frozenset({"Vanderbilt"}))),
        source="The SEC's tracked schools that play softball (15; Vanderbilt has no team). Run from about 2027-01-15.",
        in_all=False,
    ),
    Candidate(
        _league(
            "ncaaw-softball-big-ten", "NCAA Softball (Big Ten)", _softball_teams("ncaaw-big-ten", frozenset({"USC"}))
        ),
        source="The Big Ten's tracked schools that play softball (17; USC has no team). Run from about 2027-01-15.",
        in_all=False,
    ),
)


@dataclass
class TeamCount:
    team: str
    keyword: str
    # None whenever `status` is not "measured": not measured is not 0.
    events_returned: int | None = None
    attributed: int | None = None
    attributed_upcoming: int | None = None
    home_games: int | None = None
    truncated: bool | None = None
    # Checks for false matches (DECISIONS 0051, amended): upcoming attributed
    # events whose name has no "women", or names a non-game word (parking, a
    # pass); and, for a team with a home city, home games in that city.
    upcoming_without_women: int | None = None
    upcoming_non_game_word: int | None = None
    home_games_in_home_city: int | None = None
    status: str = "measured"


@dataclass
class CandidateCount:
    slug: str
    name: str
    source: str
    teams: list[TeamCount]
    unmeasured_teams: dict[str, str]
    league_keyword: str | None
    league_keyword_events: int | None = None
    league_keyword_attributed: int | None = None
    # Of those, events whose name says tournament or championship.
    league_keyword_tournament_named: int | None = None
    league_keyword_status: str | None = None
    # Unique events across teams (a game between two candidate teams counts once).
    unique_attributed: int | None = None
    unique_attributed_upcoming: int | None = None
    teams_with_upcoming: int | None = None
    teams_total: int = 0
    complete: bool = False
    teams_searched: bool = True


_TOURNAMENT_WORD = re.compile(r"\b(tournament|championships?)\b", re.IGNORECASE)
_WOMEN_WORD = re.compile(r"\bwomen", re.IGNORECASE)
_NON_GAME_WORD = re.compile(
    r"\b(parking|tailgate|suites?|pass(es)?|packages?|season tickets?|memberships?|camps?|clinics?|vouchers?)\b",
    re.IGNORECASE,
)


def _is_upcoming(game: Game, today: date) -> bool:
    """Not dated before `today` (UTC). A date-TBD game is upcoming."""
    if game.date_tbd:
        return True
    day = game.start_local_date or (game.start_utc.date() if game.start_utc else None)
    return day is None or day >= today


def _attribute(team: Team, league: League, raw_events: list[dict[str, Any]]) -> list[Game]:
    """The games among raw_events the site would list on this team's page."""
    games = []
    for raw in raw_events:
        if not event_names_team(team, raw):
            continue
        game = normalize_event(raw, league_slug=league.slug, tracked_team_slug=team.slug, tracked_team_name=team.name)
        if game is not None:
            games.append(game)
    return games


def _fetch_team(
    client: DiscoveryClient, league: League, team: Team
) -> tuple[TeamCount, list[dict[str, Any]] | None, bool]:
    """(count with its status set, the raw events or None when not fetched,
    truncated)."""
    count = TeamCount(team=team.shown_name, keyword=team.name)
    if client.budget.requests_made >= MAX_REQUESTS:
        count.status = OVER_CAP
        return count, None, False
    try:
        raw_events, truncated = _search_team(client, league, team)
    except TicketmasterFetchError as exc:
        # The client has already redacted the key; GitHub also masks it.
        print(f"{league.slug}/{team.slug}: {exc}", file=sys.stderr)
        count.status = FAILED
        return count, None, False
    count.events_returned = len(raw_events)
    return count, raw_events, truncated


def _count_team(
    count: TeamCount,
    team: Team,
    games: list[Game],
    truncated: bool,
    today: date,
    upcoming_ids: set[str],
    all_ids: set[str],
    home_city: str | None = None,
) -> None:
    upcoming = [g for g in games if _is_upcoming(g, today)]
    home = [g for g in upcoming if tracked_team_is_home(team, g) is True]
    count.attributed = len(games)
    count.attributed_upcoming = len(upcoming)
    count.home_games = len(home)
    count.upcoming_without_women = sum(1 for g in upcoming if not _WOMEN_WORD.search(g.raw_event_name))
    count.upcoming_non_game_word = sum(1 for g in upcoming if _NON_GAME_WORD.search(g.raw_event_name))
    if home_city is not None:
        count.home_games_in_home_city = sum(1 for g in home if (g.venue_city or "").casefold() == home_city.casefold())
    count.truncated = truncated
    all_ids.update(g.event_id for g in games)
    upcoming_ids.update(g.event_id for g in upcoming)


def _measure_league_keyword(client: DiscoveryClient, cand: Candidate, result: CandidateCount) -> None:
    if cand.league_keyword is None:
        return
    if client.budget.requests_made >= MAX_REQUESTS:
        result.league_keyword_status = OVER_CAP
        return
    try:
        raw_events, _truncated = client.search_team_events(cand.league.slug, cand.league_keyword, ("US",))
    except TicketmasterFetchError as exc:
        print(f"{cand.league.slug} league keyword: {exc}", file=sys.stderr)
        result.league_keyword_status = FAILED
        return
    result.league_keyword_status = "measured"
    result.league_keyword_events = len(raw_events)
    result.league_keyword_attributed = sum(
        1 for raw in raw_events if any(_attribute(t, cand.league, [raw]) for t in cand.league.teams)
    )
    result.league_keyword_tournament_named = sum(
        1 for raw in raw_events if _TOURNAMENT_WORD.search(str(raw.get("name") or ""))
    )


def measure_candidate(client: DiscoveryClient, cand: Candidate, today: date) -> CandidateCount:
    upcoming_ids: set[str] = set()
    all_ids: set[str] = set()
    # Every team is searched first, then every event any search returned is
    # attributed to every team it names (build.attribute_games), as the
    # nightly build does.
    searched = cand.league.teams if cand.search_teams else ()
    fetched = [_fetch_team(client, cand.league, t) for t in searched]
    raw_by_team = {
        (cand.league.slug, t.slug): raw for t, (_c, raw, _tr) in zip(searched, fetched, strict=True) if raw is not None
    }
    league_games, _mismatched = attribute_games((cand.league,), raw_by_team)
    teams = []
    for team, (count, raw, truncated) in zip(searched, fetched, strict=True):
        if raw is not None:
            team_games = [g for g in league_games if g.tracked_team_slug == team.slug]
            _count_team(
                count, team, team_games, truncated, today, upcoming_ids, all_ids, cand.home_cities.get(team.slug)
            )
        teams.append(count)
    result = CandidateCount(
        slug=cand.league.slug,
        name=cand.league.name,
        source=cand.source,
        teams=teams,
        unmeasured_teams=dict(cand.unmeasured_teams),
        league_keyword=cand.league_keyword,
        teams_total=len(teams) + len(cand.unmeasured_teams),
        teams_searched=cand.search_teams,
    )
    _measure_league_keyword(client, cand, result)
    measured = [t for t in teams if t.status == "measured"]
    if measured:
        result.unique_attributed = len(all_ids)
        result.unique_attributed_upcoming = len(upcoming_ids)
        result.teams_with_upcoming = sum(1 for t in measured if t.attributed_upcoming)
    result.complete = len(measured) == len(teams) and not cand.unmeasured_teams
    if not cand.search_teams:
        result.complete = result.league_keyword_status == "measured"
    return result


def measure(
    client: DiscoveryClient, candidates: tuple[Candidate, ...], today: date, *, generated_at: datetime
) -> dict[str, Any]:
    results = [asdict(measure_candidate(client, c, today)) for c in candidates]
    return {
        "generated_at": generated_at.isoformat(),
        "counted_from": today.isoformat(),
        "source": "Ticketmaster Discovery API v2, the site's own search and attribution code",
        "requests_made": client.budget.requests_made,
        "bytes_received": client.budget.bytes_received,
        "candidates": results,
    }


def _cell(value: object) -> str:
    """A count, or a dash when it was not measured (never 0 for unknown)."""
    if value is None:
        return "–"
    if isinstance(value, bool):
        return "yes" if value else "no"
    return str(value)


def _candidate_markdown(c: dict[str, Any]) -> list[str]:
    measured = sum(1 for t in c["teams"] if t["status"] == "measured")
    lines = [f"## {c['name']}", "", f"Source: {c['source']}", ""]
    if not c["teams_searched"]:
        lines.append("- Teams: not searched; only the league keyword was (its events are matched to the schools)")
    else:
        lines += _team_summary(c, measured)
    lines += _keyword_line(c)
    if not c["teams_searched"]:
        return [*lines, ""]
    lines += [
        "",
        '| Team | Returned | Attributed | Upcoming | Home | Home in home city | No "women" | Non-game word'
        " | Truncated | Status |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for t in c["teams"]:
        lines.append(
            f"| {t['team']} | {_cell(t['events_returned'])} | {_cell(t['attributed'])} |"
            f" {_cell(t['attributed_upcoming'])} | {_cell(t['home_games'])} | {_cell(t['home_games_in_home_city'])} |"
            f" {_cell(t['upcoming_without_women'])} | {_cell(t['upcoming_non_game_word'])} |"
            f" {_cell(t['truncated'])} | {t['status']} |"
        )
    for team, reason in c["unmeasured_teams"].items():
        lines.append(f"| {team} | – | – | – | – | – | – | – | – | not measured: {reason} |")
    lines.append("")
    return lines


def _team_summary(c: dict[str, Any], measured: int) -> list[str]:
    return [
        f"- Teams measured: {measured} of {c['teams_total']}"
        + ("" if c["complete"] else " (incomplete: see the rows marked not measured)"),
        f"- Teams with at least one upcoming attributed event: {_cell(c['teams_with_upcoming'])}",
        f"- Unique attributed events: {_cell(c['unique_attributed'])},"
        f" upcoming: {_cell(c['unique_attributed_upcoming'])}",
    ]


def _keyword_line(c: dict[str, Any]) -> list[str]:
    if not c["league_keyword"]:
        return []
    status = c["league_keyword_status"]
    suffix = "" if status == "measured" else f" ({status})"
    return [
        f'- League keyword "{c["league_keyword"]}": {_cell(c["league_keyword_events"])} events returned,'
        f" {_cell(c['league_keyword_attributed'])} attributable to a listed team,"
        f" {_cell(c['league_keyword_tournament_named'])} named as a tournament or championship{suffix}"
    ]


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Candidate league measurement",
        "",
        f"Generated {report['generated_at']}. Upcoming means not dated before {report['counted_from']} (UTC).",
        f"{report['requests_made']} Discovery API requests, {report['bytes_received']} bytes.",
        "",
        "Counts only. Returned: events the keyword search returned. Attributed: events the site's participant"
        " check accepts for that team (what its page would list). Home: upcoming attributed events whose name"
        " says this team is at home. A dash means not measured, not zero. A team with 0 returned may have the"
        " wrong keyword.",
        "",
    ]
    for c in report["candidates"]:
        lines += _candidate_markdown(c)
    return "\n".join(lines)


def _select(arg: str) -> tuple[Candidate, ...]:
    if arg.strip() in ("", "all"):
        return tuple(c for c in CANDIDATES if c.in_all)
    by_slug = {c.league.slug: c for c in CANDIDATES}
    wanted = [s.strip() for s in arg.split(",") if s.strip()]
    unknown = [s for s in wanted if s not in by_slug]
    if unknown:
        raise ValueError(f"unknown candidate(s): {', '.join(unknown)}; known: {', '.join(by_slug)}")
    return tuple(by_slug[s] for s in wanted)


def main(argv: list[str] | None = None, *, client: DiscoveryClient | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--out", type=Path, required=True, help="directory for measure.json and measure.md")
    parser.add_argument(
        "--candidates",
        default="all",
        help="'all' (every candidate except the named-only ones) or comma-separated slugs",
    )
    args = parser.parse_args(argv)
    try:
        candidates = _select(args.candidates)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if client is None:
        api_key = os.environ.get("TICKETMASTER_API_KEY", "")
        if not api_key:
            print("TICKETMASTER_API_KEY is not set; nothing was measured.", file=sys.stderr)
            return 2
        client = DiscoveryClient(api_key)
    now = datetime.now(UTC).replace(microsecond=0)
    with client:
        report = measure(client, candidates, now.date(), generated_at=now)
    markdown = render_markdown(report)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "measure.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (args.out / "measure.md").write_text(markdown + "\n", encoding="utf-8")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(markdown + "\n")
    print(markdown)
    failed = any(t["status"] == FAILED for c in report["candidates"] for t in c["teams"]) or any(
        c["league_keyword_status"] == FAILED for c in report["candidates"]
    )
    # Every count is written either way; a failed fetch still fails the run.
    return 1 if failed else 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
