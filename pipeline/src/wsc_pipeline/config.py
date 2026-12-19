"""Static registry of leagues and teams this product tracks, plus run config.

Every team here is tracked because it appears in the current (2026-09-13,
per [moved to private strategy notes] and Wikipedia season pages) roster of an
in-scope league. No league's own schedule feed is used (see
docs/LICENSES-AND-ATTRIBUTION.md and docs/DECISIONS.md 0006) -- these lists
exist only to drive Ticketmaster Discovery API keyword queries. Adding a
team or a league is a data change here, not a code change.

AUSL was added 2026-09-14 (docs/DECISIONS.md 0008) using the six permanent,
city-based franchises of its 2026 season, per
https://en.wikipedia.org/wiki/2026_AUSL_season (read 2026-09-14) and
https://www.espn.com/mlb/story/_/id/49000604/athletes-unlimited-softball-league-schedule-teams-players
(read 2026-09-14). AUSL is Athletes Unlimited's softball league; Athletes
Unlimited's other three disciplines (basketball, lacrosse, volleyball) are
NOT tracked -- see LEAGUES_EXAMINED_NOT_INCLUDED below for why.

NCAA women's basketball (Big Ten only) was added 2026-09-16 (docs/DECISIONS.md
0010) using the conference's 18 members for the 2026-27 season, per
https://bigten.org/wbb/article/60396/ (read 2026-09-16). Unlike a WNBA/NWSL/
PWHL/AUSL team name, a bare school nickname (e.g. "Iowa Hawkeyes") is shared
across every sport that school plays, so each team name below is suffixed
"Womens Basketball" to disambiguate the Ticketmaster keyword search --
matching the naming Ticketmaster's own artist pages already use (confirmed
per team before adding any of them, see docs/LICENSES-AND-ATTRIBUTION.md).
The other ~332 Division I women's basketball programs, and every NCAA
women's sport other than basketball, are NOT tracked -- see
LEAGUES_EXAMINED_NOT_INCLUDED below for why.

NCAA women's basketball (SEC) was added 2026-11-02 (docs/DECISIONS.md 0023)
the same way, with the SEC's 16 members for 2026-27. Each keyword was
measured on the Discovery API before it was added (the measure-leagues
workflow, run on the branch that added it): Georgia is "Georgia Bulldogs",
not "Georgia Lady Bulldogs", which found 2 events and matched none.

NCAA women's basketball (Big 12) was added 2026-12-19 (docs/DECISIONS.md 0051)
the same way, with the Big 12's 16 members for 2026-27 (big12sports.com's
women's basketball standings, read 2026-12-19), once the SEC pages had been
indexed and shown in search (the 0023 condition). The keywords were measured
on the Discovery API first; Kansas also excludes Arkansas, whose name holds
"Kansas".

WPBL (Women's Pro Baseball League) was examined 2026-09-16 (docs/DECISIONS.md
0011) and NOT added: it is a real, currently operating league with fixed
team franchises, so team identity was never the blocker, and licensing was
moot as usual -- but a direct Ticketmaster search for all four of its 2026
teams and the bare league name returned zero results across the board.

USL W League was examined 2026-09-16 (docs/DECISIONS.md 0014) and NOT
added: its 96-club 2026 roster was checked against Ticketmaster and came
back with zero clubs carrying a confirmed, correctly-scoped, current
listing in a 16-club spot-check -- see LEAGUES_EXAMINED_NOT_INCLUDED below.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date, timedelta


@dataclass(frozen=True)
class Team:
    """One tracked team. A team's name used to do four jobs at once: its URL
    slug, the keyword sent to Ticketmaster, the name pages and calendars
    show, and the text that recognizes it in an event. Each now has its own
    field, and every optional one defaults to the old behavior, so a team
    that sets none of them publishes exactly what it always did
    (docs/DECISIONS.md 0017 says how to rename a team).

    slug: the URL segment of the team's page, feed (`/ics/<league>/<slug>.ics`)
    and data file. Subscribers' calendar apps hold the feed URL, and a static
    host cannot redirect an `.ics` request, so a slug that has been published
    never changes; a rename keeps it (or moves it to `former_slugs`).
    name: the Ticketmaster keyword, and the default display name. Kept as the
    keyword so a rename needs no change to the queries.
    """

    slug: str
    name: str
    # Longer names of OTHER teams that contain this team's name as a phrase,
    # so the participant check would otherwise accept their games (see
    # KEYWORD_COLLISIONS below and normalize.team_is_participant).
    not_this_team: tuple[str, ...] = ()
    # What pages, calendar names and link text show. None: `name`.
    display_name: str | None = None
    # Extra names to search Ticketmaster for, and to accept as this team in an
    # event (a previous name during a rename). Each one is one more request
    # per build, counted in the crawl budget.
    search_names: tuple[str, ...] = ()
    # Slugs this team used to have. The same feed is still published at each
    # old path (so no subscriber gets a 404), and the old page is a small
    # notice that points to the new one. Never listed in the sitemap.
    former_slugs: tuple[str, ...] = ()
    # One plain sentence about a move or rename ("The Connecticut Sun moved
    # to Houston and became the Houston Comets for the 2027 WNBA season."),
    # shown on the team page and on the notice page at each former slug, so
    # a fan who knew the old name sees why the page changed. A fact about the
    # team only: nothing about games, which come from the listings. None: no
    # note.
    history_note: str | None = None
    # What a page <title>, meta description and <h1> call the team when
    # `shown_name` is too long or not what a fan searches ("Ohio State women's
    # basketball", not the Ticketmaster keyword "Ohio State Buckeyes Womens
    # Basketball"), and the league roster, "more teams" links and no-home-game
    # note too (DECISIONS 0040). Not part of any feed or data file; the rest
    # of the page keeps `shown_name`. None: `shown_name`.
    title_name: str | None = None
    # A college team's school ("Penn State") and its mascots ("Nittany
    # Lions", plus any short form Ticketmaster uses, such as "Vols"). With a
    # school set, an event side also names the team when it is that school's
    # women's basketball under any spelling Ticketmaster uses
    # (normalize.side_names_college_team): "Penn State Lady Lion Basketball",
    # "University of Texas Women's Basketball", "Minnesota Gophers Womens
    # Basketball". None: matched by names only.
    school: str | None = None
    mascots: tuple[str, ...] = ()

    @property
    def shown_name(self) -> str:
        return self.display_name or self.name

    @property
    def search_title_name(self) -> str:
        return self.title_name or self.shown_name

    @property
    def all_names(self) -> tuple[str, ...]:
        """Every name this team is searched for and recognized by."""
        return (self.name, *self.search_names)

    @property
    def match_names(self) -> tuple[str, ...]:
        """all_names plus the title name, for recognizing the team as one
        side of an event's matchup: Ticketmaster names some Big Ten home games
        "Nebraska Women's Basketball vs ...", which the keyword "Nebraska
        Cornhuskers Womens Basketball" does not contain."""
        return (*self.all_names, self.title_name) if self.title_name else self.all_names


@dataclass(frozen=True)
class League:
    slug: str
    name: str
    country_codes: tuple[str, ...]
    teams: tuple[Team, ...]
    schedule_source_used: bool = False
    schedule_source_note: str = ""
    # For structured data (structured_data.py): the sport as schema.org's
    # free-text `sport`, and the real name of the organisation the teams
    # belong to (a league, or the Big Ten Conference). Empty = not stated.
    sport: str = ""
    organization_name: str = ""
    # An override of GAME_DURATIONS for this league (a league whose games run
    # longer or shorter than its sport's usual). None = use the sport's.
    game_duration: timedelta | None = None
    # What a league page's <title> and <h1> call the league when its `name`
    # is not what a fan searches ("Big Ten women's basketball", not "NCAA
    # Women's Basketball (Big Ten)"), and the short label a team page's meta
    # description puts after the team ("Nebraska women's basketball (Big
    # Ten)"). None: `name`. Neither changes a slug, feed or data file.
    title_name: str | None = None
    short_name: str | None = None

    @property
    def search_title_name(self) -> str:
        return self.title_name or self.name

    @property
    def search_short_name(self) -> str:
        return self.short_name or self.name


# How long a game is assumed to last, per sport (League.sport), for the
# estimated end time of a calendar event: Ticketmaster publishes a start and
# never an end, so DTEND is an estimate and every event that carries one says
# so in its description (ics.END_ESTIMATE_NOTE). The values are rounded-up
# typical lengths, defaults the maintainer can change here or per league
# (League.game_duration), not measurements: a game that runs long or short
# still ends when it ends. A sport missing from this table gets no DTEND at
# all, never a guessed one (DECISIONS 0015).
GAME_DURATIONS: dict[str, timedelta] = {
    "Basketball": timedelta(hours=2, minutes=30),
    "Soccer": timedelta(hours=2),
    "Ice hockey": timedelta(hours=2, minutes=30),
    "Softball": timedelta(hours=2),
}


def estimated_duration(league: League) -> timedelta | None:
    """The assumed length of one of this league's games: its own override,
    else its sport's entry in GAME_DURATIONS, else None (no end time is
    written for it)."""
    if league.game_duration is not None:
        return league.game_duration
    return GAME_DURATIONS.get(league.sport)


# Other teams whose names contain a tracked team's name, found in live
# data rather than guessed. The live build of 2026-09-17 put six games of
# Monterey Bay FC (USL Championship, a men's club) on NWSL Bay FC's page
# and in its calendar: "Bay FC" is a contiguous phrase inside
# "Monterey Bay FC", so the phrase check (DECISIONS 0009) accepted them.
KEYWORD_COLLISIONS: dict[str, tuple[str, ...]] = {
    "Bay FC": ("Monterey Bay FC",),
}


def _teams(*names: str) -> tuple[Team, ...]:
    return tuple(Team(slug=_slugify(n), name=n, not_this_team=KEYWORD_COLLISIONS.get(n, ())) for n in names)


def title_name_for(league_slug: str, shown_name: str) -> str:
    """The name page titles and descriptions use for a team: its
    `title_name`, else the name as shown. A team not in the registry (a
    test's, or one removed) keeps the name it was given."""
    for lg in LEAGUES:
        if lg.slug == league_slug:
            for team in lg.teams:
                if team.shown_name == shown_name:
                    return team.search_title_name
    return shown_name


def history_note_for(league_slug: str, team_slug: str) -> str | None:
    """The team's `history_note`, or None: a team without one, or not in the
    registry (a test's)."""
    for lg in LEAGUES:
        if lg.slug == league_slug:
            for team in lg.teams:
                if team.slug == team_slug:
                    return team.history_note
    return None


def league_names_for(league_slug: str, name: str) -> tuple[str, str]:
    """(title name, short name) for a league: what its page heading and a
    team page's meta description call it. A league not in the registry keeps
    the name it was given for both."""
    for lg in LEAGUES:
        if lg.slug == league_slug:
            return lg.search_title_name, lg.search_short_name
    return name, name


def _slugify(name: str) -> str:
    return name.lower().replace(" ", "-").replace(".", "")


# Every other school whose "<School> women's basketball" contains an SEC
# school's as a phrase: "Middle Tennessee women's basketball" contains
# "Tennessee women's basketball", so the participant check would accept a
# Middle Tennessee game for Tennessee (the title name is one of the names a
# team is recognized by, Team.match_names). These are taken out of an event
# before matching, as KEYWORD_COLLISIONS is (DECISIONS 0022, 0023).
# "Southeast" is for Southeast Missouri; "Middle" for Middle Tennessee.
COLLEGE_DIRECTION_PREFIXES: tuple[str, ...] = (
    "North",
    "South",
    "Northern",
    "Southern",
    "Eastern",
    "Western",
    "Central",
    "East",
    "West",
    "Middle",
    "Southeast",
)


# Kansas's exclusions beyond the directions: "Kansas women's basketball" is
# a phrase inside "Arkansas women's basketball", so without these an
# Arkansas game would be a Kansas game (DECISIONS 0022, 0051).
KANSAS_IS_NOT: tuple[str, ...] = ("Arkansas women's basketball", "Arkansas Razorbacks Womens Basketball")


def _college_team(
    slug: str,
    school: str,
    mascot: str,
    *,
    search_names: tuple[str, ...] = (),
    other_mascots: tuple[str, ...] = (),
) -> Team:
    """One school, named the Big Ten way (DECISIONS 0010): the Ticketmaster
    keyword and shown name "<School> <Mascot> Womens Basketball", titled
    "<School> women's basketball", with the other schools whose names contain
    this one's excluded (COLLEGE_DIRECTION_PREFIXES). The slug is given, not
    derived: "Texas A&M" has a character no slug may carry.

    search_names: more Ticketmaster names to search, for a school whose own
    home games are listed under a name the keyword search does not return
    ("Penn State Lady Lion Basketball"). other_mascots: a short form of the
    mascot Ticketmaster uses ("Vols" for the Lady Volunteers)."""
    return Team(
        slug=slug,
        name=f"{school} {mascot} Womens Basketball",
        not_this_team=tuple(f"{d} {school} women's basketball" for d in COLLEGE_DIRECTION_PREFIXES),
        title_name=f"{school} women's basketball",
        search_names=search_names,
        school=school,
        mascots=(mascot, *other_mascots),
    )


LEAGUES: tuple[League, ...] = (
    League(
        slug="wnba",
        name="WNBA",
        country_codes=("US", "CA"),
        teams=(
            *_teams(
                "Minnesota Lynx",
                "Golden State Valkyries",
                "Las Vegas Aces",
                "Atlanta Dream",
                "Indiana Fever",
                "New York Liberty",
                "Washington Mystics",
                "Dallas Wings",
                "Portland Fire",
                "Chicago Sky",
                "Los Angeles Sparks",
                "Phoenix Mercury",
                "Toronto Tempo",
            ),
            # The Connecticut Sun, sold and moved to Houston for the 2027
            # season (DECISIONS 0033). The old feed URL keeps publishing the
            # same feed and the old page points here. "Connecticut Sun" stays
            # searched, and accepted in event names, while any Ticketmaster
            # listing still uses it.
            Team(
                slug="houston-comets",
                name="Houston Comets",
                search_names=("Connecticut Sun",),
                former_slugs=("connecticut-sun",),
                history_note=(
                    "The Connecticut Sun moved to Houston and became the Houston Comets for the 2027 WNBA season."
                ),
            ),
            *_teams("Seattle Storm"),
        ),
        schedule_source_used=False,
        schedule_source_note=(
            "WNBA's own schedule is not used: its Terms of Use §1 bans "
            "public or commercial reuse of site materials and no "
            "machine-readable feed exists. Games below are Ticketmaster "
            "Discovery API listings for WNBA teams, not a WNBA feed."
        ),
        sport="Basketball",
        organization_name="Women's National Basketball Association",
    ),
    League(
        slug="nwsl",
        name="NWSL",
        country_codes=("US",),
        teams=_teams(
            "Angel City",
            "Bay FC",
            "Boston Legacy",
            "Chicago Stars",
            "Denver Summit",
            "Gotham FC",
            "Houston Dash",
            "Kansas City Current",
            "North Carolina Courage",
            "Orlando Pride",
            "Portland Thorns",
            "Racing Louisville",
            "San Diego Wave",
            "Seattle Reign",
            "Utah Royals",
            "Washington Spirit",
        ),
        schedule_source_used=False,
        schedule_source_note=(
            "NWSL's own schedule is not used: its Terms of Use page is an "
            "unreadable JavaScript shell (unknown = not used). Games below "
            "are Ticketmaster Discovery API listings for NWSL teams, not "
            "an NWSL feed."
        ),
        sport="Soccer",
        organization_name="National Women's Soccer League",
    ),
    League(
        slug="pwhl",
        name="PWHL",
        country_codes=("US", "CA"),
        teams=(
            *_teams("Boston Fleet"),
            # The four 2026-27 expansion teams were "PWHL <city>" until the
            # league announced their names on 2026-11-10 (thepwhl.com's team
            # pages, read 2026-11-14). Ticketmaster renamed most of their
            # listings the next day, and from the 2026-11-12 build their own
            # pages and feeds lost every game listed under the new name
            # (DECISIONS 0041). Each team moves to a slug of its new name, and
            # its old slug is a former slug, as for the Comets (DECISIONS
            # 0033): the same feed, byte for byte, stays published at the old
            # address, and the old page is a notice pointing to the new one.
            # The old name stays searched while any listing uses it, and the
            # French name Ticketmaster gives the Victoire's home games is
            # searched too.
            Team(
                slug="detroit-clutch",
                former_slugs=("pwhl-detroit",),
                name="Detroit Clutch",
                search_names=("PWHL Detroit",),
                history_note="PWHL Detroit is now the Detroit Clutch. The league announced the name on November 10, 2026.",
            ),
            Team(
                slug="hamilton-havoc",
                former_slugs=("pwhl-hamilton",),
                name="Hamilton Havoc",
                search_names=("PWHL Hamilton", "Havoc de Hamilton"),
                history_note="PWHL Hamilton is now the Hamilton Havoc. The league announced the name on November 10, 2026.",
            ),
            *_teams("Minnesota Frost"),
            # Ticketmaster also names the Victoire's home games in French, "La
            # Victoire De Montréal v PWHL Hamilton" (the 2026-27 home opener,
            # live 2026-11-04), which "Montreal Victoire" is not a phrase of.
            # The French name is a second search and a second recognized name.
            Team(slug="montreal-victoire", name="Montreal Victoire", search_names=("Victoire de Montréal",)),
            *_teams(
                "New York Sirens",
                "Ottawa Charge",
            ),
            Team(
                slug="san-jose-sea-lions",
                former_slugs=("pwhl-san-jose",),
                name="San Jose Sea Lions",
                search_names=("PWHL San Jose", "Sea Lions de San José"),
                history_note=(
                    "PWHL San Jose is now the San Jose Sea Lions. The league announced the name on November 10, 2026."
                ),
            ),
            *_teams(
                "Seattle Torrent",
                "Toronto Sceptres",
                "Vancouver Goldeneyes",
            ),
            Team(
                slug="vegas-vanguards",
                former_slugs=("pwhl-las-vegas",),
                name="Vegas Vanguards",
                search_names=("PWHL Las Vegas", "Vanguards de Vegas"),
                history_note=(
                    "PWHL Las Vegas is now the Vegas Vanguards. The league announced the name on November 10, 2026."
                ),
            ),
        ),
        schedule_source_used=False,
        schedule_source_note=(
            "PWHL's own schedule (the HockeyTech feed) is not used: its "
            "Terms of Use clause (xi) bans automated scripts and limits "
            "use to personal, non-commercial home use. Games below are "
            "Ticketmaster Discovery API listings for PWHL teams, not the "
            "PWHL/HockeyTech feed."
        ),
        sport="Ice hockey",
        organization_name="Professional Women's Hockey League",
    ),
    League(
        slug="ausl",
        name="AUSL",
        country_codes=("US",),
        teams=_teams(
            "Chicago Bandits",
            "Carolina Blaze",
            "Portland Cascade",
            "Oklahoma City Spark",
            "Utah Talons",
            "Texas Volts",
        ),
        schedule_source_used=False,
        schedule_source_note=(
            "AUSL's own schedule (theausl.com, operated by Athletes "
            "Unlimited) is not used: its Terms of Service ban automated "
            "access and commercial exploitation of site content, same as "
            "auprosports.com's terms. Games below are Ticketmaster "
            "Discovery API listings for AUSL teams, not an AUSL feed."
        ),
        sport="Softball",
        organization_name="Athletes Unlimited Softball League",
    ),
    League(
        slug="ncaaw-big-ten",
        name="NCAA Women's Basketball (Big Ten)",
        country_codes=("US",),
        teams=(
            _college_team("illinois-fighting-illini-womens-basketball", "Illinois", "Fighting Illini"),
            _college_team("indiana-hoosiers-womens-basketball", "Indiana", "Hoosiers"),
            _college_team("iowa-hawkeyes-womens-basketball", "Iowa", "Hawkeyes"),
            _college_team("maryland-terrapins-womens-basketball", "Maryland", "Terrapins"),
            _college_team("michigan-wolverines-womens-basketball", "Michigan", "Wolverines"),
            _college_team("michigan-state-spartans-womens-basketball", "Michigan State", "Spartans"),
            _college_team("minnesota-golden-gophers-womens-basketball", "Minnesota", "Golden Gophers"),
            _college_team("nebraska-cornhuskers-womens-basketball", "Nebraska", "Cornhuskers"),
            _college_team("northwestern-wildcats-womens-basketball", "Northwestern", "Wildcats"),
            _college_team("ohio-state-buckeyes-womens-basketball", "Ohio State", "Buckeyes"),
            # Oregon's own home games are listed as "Oregon Women's Basketball"
            # (Ticketmaster artist 896741), which a search for the keyword does not
            # return (live 2026-11-05).
            _college_team(
                "oregon-ducks-womens-basketball", "Oregon", "Ducks", search_names=("Oregon Women's Basketball",)
            ),
            # Penn State's own home games are listed as "Penn State Lady Lion
            # Basketball" (Ticketmaster artist 849595, linked from gopsusports.com),
            # which a search for the keyword does not return (live 2026-11-05).
            _college_team(
                "penn-state-nittany-lions-womens-basketball",
                "Penn State",
                "Nittany Lions",
                search_names=("Penn State Lady Lion Basketball",),
            ),
            _college_team("purdue-boilermakers-womens-basketball", "Purdue", "Boilermakers"),
            _college_team("rutgers-scarlet-knights-womens-basketball", "Rutgers", "Scarlet Knights"),
            _college_team("ucla-bruins-womens-basketball", "UCLA", "Bruins"),
            _college_team("usc-trojans-womens-basketball", "USC", "Trojans"),
            _college_team("washington-huskies-womens-basketball", "Washington", "Huskies"),
            _college_team("wisconsin-badgers-womens-basketball", "Wisconsin", "Badgers"),
        ),
        schedule_source_used=False,
        schedule_source_note=(
            "No NCAA women's basketball schedule source -- not NCAA.com, "
            "not NCAA.org, not any individual school's athletics site -- "
            "is used: their Terms of Service ban commercial exploitation "
            "of their content (same blanket shape as every other league "
            "here) and there is no unified machine-readable feed across "
            "Division I programs. Games below are Ticketmaster Discovery "
            "API listings for Big Ten women's basketball teams, not any "
            "NCAA or school feed. Team names are suffixed 'Womens "
            "Basketball' to disambiguate the keyword search, since a "
            "school's nickname alone spans every sport it fields. Limited "
            "to the Big Ten's 18 teams, not all ~350 Division I programs."
        ),
        sport="Basketball",
        organization_name="Big Ten Conference",
        title_name="Big Ten women's basketball",
        short_name="Big Ten",
    ),
    League(
        slug="ncaaw-sec",
        name="NCAA Women's Basketball (SEC)",
        country_codes=("US",),
        teams=(
            _college_team("alabama-crimson-tide-womens-basketball", "Alabama", "Crimson Tide"),
            _college_team("arkansas-razorbacks-womens-basketball", "Arkansas", "Razorbacks"),
            _college_team("auburn-tigers-womens-basketball", "Auburn", "Tigers"),
            _college_team("florida-gators-womens-basketball", "Florida", "Gators"),
            _college_team("georgia-bulldogs-womens-basketball", "Georgia", "Bulldogs"),
            _college_team("kentucky-wildcats-womens-basketball", "Kentucky", "Wildcats"),
            _college_team("lsu-tigers-womens-basketball", "LSU", "Tigers"),
            _college_team("mississippi-state-bulldogs-womens-basketball", "Mississippi State", "Bulldogs"),
            _college_team("missouri-tigers-womens-basketball", "Missouri", "Tigers"),
            _college_team("oklahoma-sooners-womens-basketball", "Oklahoma", "Sooners"),
            _college_team("ole-miss-rebels-womens-basketball", "Ole Miss", "Rebels"),
            _college_team("south-carolina-gamecocks-womens-basketball", "South Carolina", "Gamecocks"),
            # Ticketmaster names Tennessee's road games "Tennessee Vols Womens
            # Basketball" (at Texas A&M, Texas, Mississippi State, Vanderbilt).
            _college_team(
                "tennessee-lady-volunteers-womens-basketball", "Tennessee", "Lady Volunteers", other_mascots=("Vols",)
            ),
            _college_team("texas-longhorns-womens-basketball", "Texas", "Longhorns"),
            _college_team("texas-am-aggies-womens-basketball", "Texas A&M", "Aggies"),
            _college_team("vanderbilt-commodores-womens-basketball", "Vanderbilt", "Commodores"),
        ),
        schedule_source_used=False,
        schedule_source_note=(
            "No NCAA women's basketball schedule source -- not NCAA.com, "
            "not NCAA.org, not secsports.com, not any school's athletics "
            "site -- is used, for the same reasons as the Big Ten. Games "
            "below are Ticketmaster Discovery API listings for SEC women's "
            "basketball teams, not any NCAA, conference or school feed. "
            "Limited to the SEC's 16 teams."
        ),
        sport="Basketball",
        organization_name="Southeastern Conference",
        title_name="SEC women's basketball",
        short_name="SEC",
    ),
    League(
        slug="ncaaw-big-12",
        name="NCAA Women's Basketball (Big 12)",
        country_codes=("US",),
        teams=(
            _college_team("arizona-wildcats-womens-basketball", "Arizona", "Wildcats"),
            # Arizona State's own home games are listed as "Sun Devil Women's
            # Basketball v <team>" (2026-12-19 run 50521057145: 9 upcoming
            # home games, all in Tempe, with this name searched; 0 without).
            _college_team(
                "arizona-state-sun-devils-womens-basketball",
                "Arizona State",
                "Sun Devils",
                search_names=("Sun Devil Women's Basketball",),
            ),
            _college_team("baylor-bears-womens-basketball", "Baylor", "Bears"),
            _college_team("byu-cougars-womens-basketball", "BYU", "Cougars"),
            _college_team("cincinnati-bearcats-womens-basketball", "Cincinnati", "Bearcats"),
            _college_team("colorado-buffaloes-womens-basketball", "Colorado", "Buffaloes"),
            _college_team("houston-cougars-womens-basketball", "Houston", "Cougars"),
            # One Iowa State game is listed only as "Iowa State Women's
            # Basketball" (2026-12-19 runs 50507615891 and 50509418676: 19
            # upcoming with this name searched, 18 without).
            _college_team(
                "iowa-state-cyclones-womens-basketball",
                "Iowa State",
                "Cyclones",
                search_names=("Iowa State Women's Basketball",),
            ),
            # "Kansas women's basketball" is inside "Arkansas women's
            # basketball" (an SEC school), so Arkansas's names are not Kansas.
            replace(
                _college_team("kansas-jayhawks-womens-basketball", "Kansas", "Jayhawks"),
                not_this_team=(
                    *(f"{d} Kansas women's basketball" for d in COLLEGE_DIRECTION_PREFIXES),
                    *KANSAS_IS_NOT,
                ),
            ),
            _college_team("kansas-state-wildcats-womens-basketball", "Kansas State", "Wildcats"),
            _college_team("oklahoma-state-cowgirls-womens-basketball", "Oklahoma State", "Cowgirls"),
            _college_team("tcu-horned-frogs-womens-basketball", "TCU", "Horned Frogs"),
            # "Texas Tech Lady Raiders Womens Basketball" returned no event on
            # 2026-12-19 (run 50509418676); with the Red Raiders name, "Texas
            # Tech Women's Basketball" and both mascots searched, 17 were
            # attributed, 9 at home (run 50507615891).
            _college_team(
                "texas-tech-red-raiders-womens-basketball",
                "Texas Tech",
                "Red Raiders",
                search_names=("Texas Tech Women's Basketball",),
                other_mascots=("Lady Raiders",),
            ),
            _college_team("ucf-knights-womens-basketball", "UCF", "Knights"),
            _college_team("utah-utes-womens-basketball", "Utah", "Utes"),
            _college_team("west-virginia-mountaineers-womens-basketball", "West Virginia", "Mountaineers"),
        ),
        schedule_source_used=False,
        schedule_source_note=(
            "No NCAA women's basketball schedule source -- not NCAA.com, "
            "not NCAA.org, not big12sports.com, not any school's athletics "
            "site -- is used, for the same reasons as the Big Ten. Games "
            "below are Ticketmaster Discovery API listings for Big 12 "
            "women's basketball teams, not any NCAA, conference or school "
            "feed. Limited to the Big 12's 16 teams."
        ),
        sport="Basketball",
        organization_name="Big 12 Conference",
        title_name="Big 12 women's basketball",
        short_name="Big 12",
    ),
)

LEAGUES_EXAMINED_NOT_INCLUDED: tuple[dict[str, str], ...] = (
    {
        "name": (
            "NCAA women's basketball outside the Big Ten, the SEC and the Big 12, and NCAA women's sports "
            "other than basketball"
        ),
        "reason": (
            "Big Ten women's basketball is a tracked league (see above) via "
            "Ticketmaster team-keyword search, same as WNBA/NWSL/PWHL/AUSL "
            "-- added 2026-09-16, the SEC added 2026-11-02 and the Big 12 added "
            "2026-12-19, after confirming "
            "real Ticketmaster inventory (dedicated '<School> Womens "
            "Basketball' artist pages carrying real dated 2026-27 games) "
            "across Big Ten programs, not just a couple of blue bloods. The "
            "other ~300 Division I women's basketball programs, and every "
            "NCAA women's sport other than basketball (soccer, volleyball, "
            "softball, etc.), remain untracked. Not a licensing gap -- "
            "NCAA.com's and NCAA.org's Terms of Service ban commercial "
            "exploitation of their own content, same shape as every other "
            "league here, but neither site is scraped either "
            "way, same as every tracked league. The gap is that "
            "Ticketmaster coverage and conference-by-conference team-roster "
            "stability have not been checked for the remaining programs or "
            "sports -- team roster/Ticketmaster coverage not yet scoped, "
            "same bucket as Unrivaled and LOVB below."
        ),
    },
    {
        "name": "Unrivaled",
        "reason": (
            'Terms of use ban automated collection and name "collecting '
            'product prices" as a prohibited commercial purpose. Not '
            "configured as a tracked league (team roster/Ticketmaster "
            "coverage not yet scoped)."
        ),
    },
    {
        "name": "LOVB (League One Volleyball)",
        "reason": (
            "Terms and conditions ban commercial use and data mining/robots. "
            "Not configured as a tracked league (team roster/Ticketmaster "
            "coverage not yet scoped)."
        ),
    },
    {
        "name": "Athletes Unlimited (basketball, lacrosse, volleyball)",
        "reason": (
            "AUSL, the softball league Athletes Unlimited operates, is a "
            "tracked league (see above) via Ticketmaster team-keyword "
            "search, same as WNBA/NWSL/PWHL -- added 2026-09-14. "
            "Athletes Unlimited's other three "
            "disciplines are not tracked: basketball, lacrosse, and "
            "volleyball each play a single host-city season with teams "
            "re-drafted weekly by rotating captains (e.g. basketball's "
            "'Gold Rush'/'Rhythm'/'Glow'/'Eclipse'), so there is no "
            "fixed, season-long team name to keyword-search for, unlike a "
            "city franchise. Not a licensing gap -- theausl.com's own "
            "Terms of Service (same automated-access and commercial-use "
            "bans as auprosports.com) rules out AUSL's own site either "
            "way, since only Ticketmaster is queried."
        ),
    },
    {
        "name": "WPBL (Women's Pro Baseball League)",
        "reason": (
            "Real, currently operating league (inaugural season started "
            "2026-08-01) with four fixed city franchises -- same "
            "team-identity shape as WNBA/NWSL/PWHL/AUSL. Not a licensing "
            "gap: WPBL's own site has no Terms of Use page at all and a "
            "permissive robots.txt, the least restrictive of any league "
            "examined -- moot anyway, since no league's own site is ever "
            "read. Not configured as a tracked league because "
            "Ticketmaster coverage is zero: WPBL's own tickets page names "
            "TicketReturn, not Ticketmaster, as its ticketing partner, "
            "and a direct Ticketmaster search for all four 2026 teams "
            "plus the bare league name returned zero results across the "
            "board, confirmed 2026-09-16."
        ),
    },
    {
        "name": "USL W League",
        "reason": (
            "Examined 2026-09-16 and not added -- coverage, not licensing, "
            "is the reason (uslsoccer.com's Terms of Use would fail the "
            "same way every other league's do, but that was never the "
            "blocker). The 2026 "
            "season has 96 clubs across 16 divisions, a much larger and "
            "more volatile roster than any tracked league. A 16-club "
            "Ticketmaster spot-check spanning pro-affiliated and "
            "independent clubs found zero with a confirmed, "
            "correctly-scoped, current Ticketmaster listing; the few "
            "clubs with any Ticketmaster presence returned either no "
            "events or only their affiliated men's team's games. Two "
            "clubs (Racing Louisville FC, North Carolina Courage U23) "
            "also collide by name with already-tracked NWSL franchises. "
            "No scoped subset presented itself the way Big Ten (NCAA) or "
            "six franchises (AUSL) did."
        ),
    },
)


@dataclass(frozen=True)
class PublishGuard:
    """Thresholds for the vanished-games check (guard.py, docs/adr/0006).

    The check compares each build with what the live site published last.
    A game "vanishes" when the previous publish listed it, it was to start
    more than `settle_hours` after this build, and this build no longer
    lists it (and the previous publish had not marked it cancelled or
    postponed). Games that simply started and left the listing since last
    night are not counted, so a season that ends, or a league that is out
    of season, vanishes nothing.

    A build is REFUSED (nothing is written, the last good deploy stays
    live) when, for any league that has no active override below:

    - the league's calendar would be empty although the previous publish
      had at least one upcoming game (no minimum: an empty feed is never
      published over a non-empty one), or
    - the league had at least `min_previous_upcoming` upcoming games and
      more than `max_league_vanished_share` of them vanished, or
    - a team had at least `min_previous_upcoming` upcoming games and every
      one of them vanished.

    Smaller drops are listed in COVERAGE.txt but never block.

    One more check FLAGS a build without refusing it: a team that had at
    least `min_previous_upcoming` upcoming games and lost more than
    `flag_team_vanished_share` of them, but not all (all is the team rule
    above). The build publishes, and the guard writes a warning to the run
    log, a `::warning` annotation under GitHub Actions and a FLAGGED line in
    COVERAGE.txt, which the pages workflow copies into the job summary. This
    is the rename case of 2026-11-12: Ticketmaster renamed the PWHL expansion
    teams' listings, PWHL Detroit lost 18 of its upcoming games and PWHL San
    Jose 16, and each kept a game or two under its old name, so the team rule
    never fired (DECISIONS 0042). It flags rather than refuses, by the
    owner's choice on 2026-11-14: a refusal freezes every league's nightly
    update for one team, and a team can lose most of a short list for
    ordinary reasons (a playoff series that ends early).

    These numbers were chosen, not measured: there is no history of
    night-to-night listing churn to measure them against (the site is
    stateless; the only record is the live site). They are deliberately
    slow to fire: one broken team keyword loses a team's whole schedule
    (the team rule), and a broken league query loses most of a league's
    (the share rule); losing a game or two is ordinary listing churn.

    Why the team rule needs 3 games, not 1: a team can lose its last one or
    two listed games for ordinary reasons. The WNBA playoffs list "if
    necessary" games (games 4 and 5 of a best-of-five) that Ticketmaster
    removes, without marking them cancelled, when the series ends early;
    on 2026-10-02 the semifinal between the Liberty and the Dream listed
    two. With a minimum of 1, every series that ends early would refuse the
    whole nightly deploy until someone accepted the removal. A team whose
    keyword breaks loses all of its games, and outside the last days of a
    season that is more than two. A league whose calendar would be empty
    is refused with no minimum (the first rule), so a small league is still
    covered.
    """

    settle_hours: int = 24
    min_previous_upcoming: int = 3
    max_league_vanished_share: float = 0.5
    flag_team_vanished_share: float = 0.5


PUBLISH_GUARD = PublishGuard()


@dataclass(frozen=True)
class GuardOverride:
    """A deliberate, dated acceptance that a league's upcoming games shrink.

    While it is active (today, in UTC, is on or before `until`), the
    publish guard still measures and prints that league's vanished games,
    but does not refuse the build for it. It stops applying by itself on
    `until`, so an off-season or a real removal cannot leave the league
    unguarded forever; the build says so once it has expired.

    `reason` is printed in every build that uses the override.
    """

    league_slug: str
    reason: str
    until: date


# Empty on purpose. Add an entry only for a shrink you have checked is real
# (Ticketmaster withdrew the listings, the league canceled the games), e.g.:
#
#   GuardOverride(
#       league_slug="pwhl",
#       reason="PWHL has withdrawn its remaining 2026 listings; checked 2026-10-02.",
#       until=date(2026, 10, 16),
#   )
#
# then re-run the pages workflow. Remove the entry once the league has games
# again; it stops applying on its own after `until` either way.
PUBLISH_GUARD_OVERRIDES: tuple[GuardOverride, ...] = ()


@dataclass(frozen=True)
class EventRemoval:
    """One Ticketmaster event that is gone from the site on purpose."""

    event_id: str
    recorded: date  # when the removal was accepted
    reason: str  # why, in a sentence: who asked, or what was checked


# Ticketmaster events that are gone from the site on purpose, one event id
# at a time (ADR 0006). Two things read it:
#
# - The build withholds every event named here from every page, feed and
#   data file, even while Ticketmaster still lists it
#   (build.without_removed_events). This is how a Ticketmaster removal
#   request is honoured within the 24 hours its terms allow
#   (docs/LICENSES-AND-ATTRIBUTION.md §2): add an entry, merge, and re-run
#   the pages workflow.
# - The publish guard: an event named here that leaves the publish is
#   reported as an accepted removal and not counted, so a real removal of a
#   few games (a playoff series that ended before its "if necessary" games,
#   a single withdrawn listing) does not block deploys. For a league-wide
#   withdrawal, PUBLISH_GUARD_OVERRIDES above is the tool.
#
# Leave entries in place: Ticketmaster does not reuse an event id. Example:
#
#   EventRemoval(
#       event_id="vvG1zZ_o30QDeE",
#       recorded=date(2026, 10, 12),
#       reason="Semifinal decided in four games; Ticketmaster removed game 5 (if needed).",
#   )
REMOVED_EVENTS: tuple[EventRemoval, ...] = ()


def all_teams() -> list[tuple[League, Team]]:
    return [(league, team) for league in LEAGUES for team in league.teams]


def league_by_slug(slug: str) -> League:
    for league in LEAGUES:
        if league.slug == slug:
            return league
    raise KeyError(slug)


_SLUG_CHARACTERS = set("abcdefghijklmnopqrstuvwxyz0123456789-")


def check_registry(leagues: tuple[League, ...]) -> None:
    """Raises ValueError when the registry would publish two things at one
    path or an unusable one: a duplicate league slug, a slug (current or
    former) used twice within a league, or a slug that is not a plain URL
    segment. Run at import and by the tests, so a bad edit fails before any
    subscriber's feed is overwritten by another team's."""
    league_slugs: set[str] = set()
    for lg in leagues:
        if lg.slug in league_slugs:
            raise ValueError(f"league slug {lg.slug!r} is used twice")
        league_slugs.add(lg.slug)
        used: dict[str, str] = {}
        for team in lg.teams:
            for kind, slug in [("slug", team.slug), *[("former slug", f) for f in team.former_slugs]]:
                if not slug or not set(slug) <= _SLUG_CHARACTERS:
                    raise ValueError(f"{lg.slug}/{team.slug}: {kind} {slug!r} is not a plain URL segment")
                if slug in used:
                    raise ValueError(f"{lg.slug}: {kind} {slug!r} of {team.name!r} is already used by {used[slug]!r}")
                used[slug] = team.name


check_registry(LEAGUES)
