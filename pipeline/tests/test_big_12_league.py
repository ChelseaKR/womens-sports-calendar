"""Big 12 women's basketball, the seventh tracked league (DECISIONS 0051).

The league follows the SEC pattern (DECISIONS 0023): the Big Ten's keyword
shape, the shared direction exclusions, and one more collision the
measurement work found (DECISIONS 0022): "Kansas women's basketball" is a
phrase inside "Arkansas women's basketball", an SEC school's.

Event names below are constructed in the shapes Ticketmaster uses; none is
claimed to be a live listing.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest
from icalendar import Calendar

from wsc_pipeline import build as build_module
from wsc_pipeline import config, feeds, official_tickets, sellers, site_data
from wsc_pipeline.config import league_by_slug
from wsc_pipeline.normalize import event_names_team, normalize_event, team_is_participant_as_any

from .conftest import make_raw_event
from .test_build import _FakeDiscoveryClient

BASE_URL = "https://nexthomegame.com"
BIG_12 = league_by_slug("ncaaw-big-12")
KANSAS_SLUG = "kansas-jayhawks-womens-basketball"
KANSAS_STATE_SLUG = "kansas-state-wildcats-womens-basketball"
ARIZONA_SLUG = "arizona-wildcats-womens-basketball"
ARIZONA_STATE_SLUG = "arizona-state-sun-devils-womens-basketball"
UTAH_SLUG = "utah-utes-womens-basketball"
HOME_GAME = "Kansas Jayhawks Womens Basketball vs Baylor Bears Womens Basketball"
NO_OFFICIAL_PAGE = {
    ARIZONA_SLUG,
    "baylor-bears-womens-basketball",
    "west-virginia-mountaineers-womens-basketball",
}


def _team(slug: str) -> config.Team:
    return next(t for t in BIG_12.teams if t.slug == slug)


def _accepts(team: config.Team, name: str) -> bool:
    return team_is_participant_as_any(team.match_names, {"name": name}, team.not_this_team)


# --- the registry ----------------------------------------------------------------------------------------------


def test_the_big_12_is_tracked_with_its_sixteen_schools():
    assert BIG_12.name == "NCAA Women's Basketball (Big 12)"
    assert BIG_12.country_codes == ("US",)
    assert BIG_12.organization_name == "Big 12 Conference"
    assert (BIG_12.search_title_name, BIG_12.search_short_name) == ("Big 12 women's basketball", "Big 12")
    assert len(BIG_12.teams) == 16
    assert BIG_12.schedule_source_used is False and "ticketmaster" in BIG_12.schedule_source_note.lower()
    for team in BIG_12.teams:
        assert team.name.endswith(" Womens Basketball"), team.name
        assert team.title_name and team.title_name.endswith(" women's basketball"), team.name
        assert team.display_name is None
        assert team.slug == config._slugify(team.name), team.slug


def test_texas_tech_and_iowa_state_are_searched_under_the_names_that_list_their_games():
    """2026-12-19 measurement (DECISIONS 0051): "Texas Tech Lady Raiders Womens
    Basketball" returned nothing; Iowa State lost one game without its
    second name. Every other school is searched by its keyword alone."""
    texas_tech = _team("texas-tech-red-raiders-womens-basketball")
    assert texas_tech.name == "Texas Tech Red Raiders Womens Basketball"
    assert texas_tech.search_names == ("Texas Tech Women's Basketball",)
    assert texas_tech.mascots == ("Red Raiders", "Lady Raiders")
    iowa_state = _team("iowa-state-cyclones-womens-basketball")
    assert iowa_state.search_names == ("Iowa State Women's Basketball",)
    arizona_state = _team(ARIZONA_STATE_SLUG)
    assert arizona_state.search_names == ("Sun Devil Women's Basketball",)
    probed = {texas_tech.slug, iowa_state.slug, arizona_state.slug}
    assert all(t.search_names == () for t in BIG_12.teams if t.slug not in probed)


def test_no_school_is_in_two_conferences():
    schools = [t.school for lg in config.LEAGUES if lg.slug.startswith("ncaaw-") for t in lg.teams]
    assert len(schools) == len(set(schools))


def test_every_big_12_school_but_three_links_its_official_ticket_page():
    missing = {t.slug for t in BIG_12.teams if official_tickets.team_page(BIG_12.slug, t.slug) is None}
    assert missing == NO_OFFICIAL_PAGE
    assert official_tickets.league_page(BIG_12.slug) is None  # each school sells its own
    for team in BIG_12.teams:
        page = official_tickets.team_page(BIG_12.slug, team.slug)
        if page is not None:
            assert official_tickets.BIG_12_CHECKED_ON in page.evidence, team.slug


# --- seller rows (DECISIONS 0013, amended 2026-12-19) ----------------------------------------------------------

# The nine schools whose own athletics site links a Paciolan store, checked
# 2026-12-19. Arizona State and Cincinnati are left out on purpose: Arizona
# State's single-game button goes to a ticketmaster.com page, and
# Cincinnati's Account Manager store sells games the Discovery API lists.
BIG_12_PACIOLAN = {
    "byu-cougars-womens-basketball": "byutickets.evenue.net",
    "colorado-buffaloes-womens-basketball": "cubuffs.evenue.net",
    "houston-cougars-womens-basketball": "uh.evenue.net",
    KANSAS_STATE_SLUG: "kstatesports.evenue.net",
    "oklahoma-state-cowgirls-womens-basketball": "okstate.evenue.net",
    "tcu-horned-frogs-womens-basketball": "gofrogs.evenue.net",
    "texas-tech-red-raiders-womens-basketball": "texastech.evenue.net",
    UTAH_SLUG: "utahutes.evenue.net",
    "west-virginia-mountaineers-womens-basketball": "wvugame.evenue.net",
}


def test_big_12_seller_rows_are_the_checked_paciolan_stores():
    in_table = {slug for (league, slug) in sellers.PRIMARY_SELLERS if league == BIG_12.slug}
    assert in_table == set(BIG_12_PACIOLAN)
    for slug, host in BIG_12_PACIOLAN.items():
        seller = sellers.PRIMARY_SELLERS[(BIG_12.slug, slug)]
        assert seller.name == "Paciolan", slug
        assert seller.team_page_url.startswith(f"https://{host}/"), slug
        assert "?" not in seller.team_page_url, slug  # no tracking parameters copied from the school's link
        assert "Checked 2026-12-19." in seller.evidence, slug
        assert seller.contrast == "not Ticketmaster", slug
    assert sellers.team_primary_seller(BIG_12.slug, ARIZONA_STATE_SLUG) is None
    assert sellers.team_primary_seller(BIG_12.slug, "cincinnati-bearcats-womens-basketball") is None


def test_a_big_12_home_game_links_the_schools_store_and_an_away_game_does_not():
    utah = _team(UTAH_SLUG)

    def buy(name: str) -> dict[str, str] | None:
        raw = make_raw_event(event_id="B12-UT", name=name, url="https://www.ticketmaster.com/event/B12-UT")
        game = normalize_event(raw, league_slug=BIG_12.slug, tracked_team_slug=utah.slug, tracked_team_name=utah.name)
        assert game is not None
        return sellers.buy_link(game)

    home = buy("Utah Utes Womens Basketball vs Baylor Bears Womens Basketball")
    assert home is not None
    assert home["url"] == "https://utahutes.evenue.net/events/WBSING" and home["seller"] == "Paciolan"
    away = buy("Baylor Bears Womens Basketball vs Utah Utes Womens Basketball")
    assert away is not None
    assert away["url"] == "https://www.ticketmaster.com/event/B12-UT"


# --- schools whose names hold another's ------------------------------------------------------------------------


COLLISIONS = [
    (KANSAS_SLUG, "Arkansas Women's Basketball vs Missouri Women's Basketball"),
    (ARIZONA_SLUG, "Northern Arizona Women's Basketball vs Weber State Women's Basketball"),
    (UTAH_SLUG, "Southern Utah Women's Basketball vs Utah Tech Women's Basketball"),
    ("colorado-buffaloes-womens-basketball", "Northern Colorado Women's Basketball vs Idaho Women's Basketball"),
]


@pytest.mark.parametrize(("slug", "name"), COLLISIONS)
def test_another_school_with_the_name_inside_is_not_this_school(slug: str, name: str):
    team = _team(slug)
    assert not _accepts(team, name)
    # Negative control: without the exclusions the same event WOULD be
    # accepted, so the assertion above is the exclusion's doing.
    assert team_is_participant_as_any(team.match_names, {"name": name}, ())


def test_kansas_excludes_arkansas_and_every_direction():
    kansas = _team(KANSAS_SLUG)
    assert set(config.KANSAS_IS_NOT) <= set(kansas.not_this_team)
    for d in config.COLLEGE_DIRECTION_PREFIXES:
        assert f"{d} Kansas women's basketball" in kansas.not_this_team


def test_a_real_kansas_game_against_arkansas_still_counts():
    kansas = _team(KANSAS_SLUG)
    assert _accepts(kansas, "Kansas Jayhawks Womens Basketball vs Arkansas Razorbacks Womens Basketball")
    assert _accepts(kansas, "Arkansas Women's Basketball vs Kansas Women's Basketball")


@pytest.mark.parametrize(
    ("slug", "other"),
    [
        (ARIZONA_SLUG, "Arizona State Sun Devils Womens Basketball vs Utah Utes Womens Basketball"),
        (KANSAS_SLUG, "Kansas State Wildcats Womens Basketball vs Utah Utes Womens Basketball"),
        (ARIZONA_STATE_SLUG, "Arizona Wildcats Womens Basketball vs Baylor Bears Womens Basketball"),
        (KANSAS_STATE_SLUG, "Kansas Jayhawks Womens Basketball vs Baylor Bears Womens Basketball"),
    ],
)
def test_a_school_is_not_its_state_school_or_the_reverse(slug: str, other: str):
    assert not _accepts(_team(slug), other)


@pytest.mark.parametrize(
    ("name", "home"),
    [
        ("Sun Devil Women's Basketball v Utah", True),
        ("Sun Devil Women's Basketball v Iowa State", True),
    ],
)
def test_arizona_states_home_games_are_found_under_its_second_name(name: str, home: bool):
    """DECISIONS 0051, amended: Ticketmaster lists Arizona State's own home
    games as "Sun Devil Women's Basketball v <team>" (run 50521057145)."""
    asu = _team(ARIZONA_STATE_SLUG)
    raw = make_raw_event(event_id="ASU-H", name=name)
    assert event_names_team(asu, raw)
    game = normalize_event(raw, league_slug=BIG_12.slug, tracked_team_slug=asu.slug, tracked_team_name=asu.name)
    assert game is not None and site_data.tracked_team_is_home(asu, game) is home
    # Negative control: without the second name the same event is not
    # Arizona State's, so the name is what finds it.
    assert not event_names_team(replace(asu, search_names=()), raw)


@pytest.mark.parametrize(
    "name",
    [
        "Sun Devil Men's Basketball v Utah",
        "Arizona Wildcats Womens Basketball vs Utah Utes Womens Basketball",
    ],
)
def test_the_second_name_takes_no_mens_game_or_other_school(name: str):
    assert not event_names_team(_team(ARIZONA_STATE_SLUG), make_raw_event(event_id="ASU-X", name=name))


# --- the home flag ------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("name", "home"),
    [
        (HOME_GAME, True),
        ("Kansas Women's Basketball vs Baylor", True),
        ("Baylor Bears Womens Basketball vs Kansas Jayhawks Womens Basketball", False),
    ],
)
def test_the_home_flag(name: str, home: bool):
    team = _team(KANSAS_SLUG)
    game = normalize_event(
        make_raw_event(event_id="B12-H", name=name),
        league_slug=BIG_12.slug,
        tracked_team_slug=team.slug,
        tracked_team_name=team.name,
    )
    assert game is not None
    assert site_data.tracked_team_is_home(team, game) is home


# --- the built site -----------------------------------------------------------------------------------------------


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> Path:
    raw = make_raw_event(
        event_id="B12-KU-1",
        name=HOME_GAME,
        date_time="2027-01-10T19:00:00Z",
        local_date="2027-01-10",
        local_time="13:00:00",
        venue_name="Allen Fieldhouse",
        venue_city="Lawrence",
        venue_state="KS",
        timezone="America/Chicago",
        url="https://www.ticketmaster.com/event/B12-KU-1",
    )
    fake = _FakeDiscoveryClient({KANSAS_SLUG: [raw]})
    out = tmp_path_factory.mktemp("big12") / "dist"
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(build_module, "DiscoveryClient", lambda api_key: fake)
        build_module.build(out_dir=out, base_url=BASE_URL, api_key="fake-key", affiliate_id=None)
    return out


def _sitemap(out: Path) -> str:
    return (out / "sitemap.xml").read_text()


def test_the_league_page_feed_and_atom_feed(built: Path):
    page = (built / "ncaaw-big-12" / "index.html").read_text()
    assert "Big 12 women&#x27;s basketball" in page
    assert f"{BASE_URL}/ncaaw-big-12/</loc>" in _sitemap(built)
    cal = Calendar.from_ical((built / "ics" / "ncaaw-big-12.ics").read_bytes())
    assert [str(e["summary"]) for e in cal.walk("VEVENT")] == [HOME_GAME]
    assert "B12-KU-1" in (built / feeds.feed_path("ncaaw-big-12")).read_text()
    assert "B12-KU-1" in (built / feeds.feed_path(feeds.ALL_KEY)).read_text()


def test_the_team_page_and_feed(built: Path):
    page = (built / "ncaaw-big-12" / KANSAS_SLUG / "index.html").read_text()
    assert "Kansas women&#x27;s basketball" in page
    assert "kuathletics.com" in page and "the school&#x27;s official ticket page" in page
    cal = Calendar.from_ical((built / "ics" / "ncaaw-big-12" / f"{KANSAS_SLUG}.ics").read_bytes())
    assert [str(e["uid"]) for e in cal.walk("VEVENT")] == ["tm-B12-KU-1@womens-sports-calendar.invalid"]


def test_the_home_page_names_the_big_12(built: Path):
    home = (built / "index.html").read_text()
    assert 'href="/ncaaw-big-12/"' in home
    assert f'href="/ncaaw-big-12/{KANSAS_SLUG}/"' in home


def test_empty_team_pages_follow_the_ticket_link_rule(built: Path):
    """DECISIONS 0020: an empty team page is indexed only when it links an
    official ticket page. Utah has one; Arizona has none."""
    sitemap_text = _sitemap(built)
    utah = (built / "ncaaw-big-12" / UTAH_SLUG / "index.html").read_text()
    arizona = (built / "ncaaw-big-12" / ARIZONA_SLUG / "index.html").read_text()
    assert 'content="noindex"' not in utah and f"/ncaaw-big-12/{UTAH_SLUG}/</loc>" in sitemap_text
    assert 'content="noindex"' in arizona and f"/ncaaw-big-12/{ARIZONA_SLUG}/</loc>" not in sitemap_text
    for team in BIG_12.teams:
        assert (built / "ics" / "ncaaw-big-12" / f"{team.slug}.ics").is_file(), team.slug
