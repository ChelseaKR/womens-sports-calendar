# Decisions

## 0001 — Static site + nightly pipeline, no runtime (2026-09-13)

A Python pipeline emits `.ics` files and static pages on a schedule; the site
is files on a CDN. Nothing runs when a visitor arrives. This is what makes
"no weekly human effort" and "nothing leaves your browser" both true, and it
is the cheapest thing to run.

## 0002 — Data posture: none, revisit with data (2026-09-13)

Per DATA-GOVERNANCE-STANDARD §4a the declared posture is "none": no analytics,
no cookies, no third-party script. Affiliate revenue is plain URLs with an
affiliate id, which needs no script and no cookie on our side. The portfolio's
other products adopted analytics the same day; this one may later, as a
per-product choice, if the numbers justify it.

*Superseded 2026-09-17 by 0012 (Google Analytics 4 on the HTML pages).*

## 0003 — Licence before bytes (2026-09-13)

A league's schedule is used only if its published terms permit reuse in a
commercial (affiliate-monetised) product, quoted verbatim in
`docs/LICENSES-AND-ATTRIBUTION.md`. The research found stats terms are hostile
(WNBA §9, ESPN, PWHL clause xi); whether the same clauses reach a *schedule*
is the first thing to establish, per league. Unknown means not used. Nobody is
contacted.

## 0004 — Ticket prices from Ticketmaster Discovery only (2026-09-13)

One price source, read under its API terms, displayed as the range Ticketmaster
publishes, never scraped from a checkout page. Where a game has no Ticketmaster
event, the site says so; it never guesses a price.

*Superseded for display by 0013 (2026-09-17): the site shows no prices.*

## 0005 — Name and domain: undecided

Owner's call. Default hosting is a subdomain of chelseakr.com.

## 0006 — No league schedule source passed licensing; Ticketmaster Discovery is the sole data source (2026-09-13)

Per `docs/LICENSES-AND-ATTRIBUTION.md` §0–1: all seven leagues examined
(WNBA, PWHL, NWSL, NCAA women's, Unrivaled, LOVB, Athletes Unlimited) fail the
licence-before-bytes test — six have terms that explicitly ban automated
and/or commercial reuse of site content (which covers a schedule; a game
schedule being "facts" is not a licence per the brief), and NWSL's terms page
is an unreadable JavaScript shell, which DECISIONS 0003 treats as "unknown"
and therefore not used. There is no "join a league feed to Ticketmaster by
venue+date" step, because there is no licence-clean league feed to join.

Instead, the pipeline queries the Ticketmaster Discovery API directly per
tracked team (keyword search, `classificationName=Sports`), and each
Ticketmaster event *is* the schedule entry: a home game, its venue, its
start time, and — where published — its price range. This still satisfies
the README's "per league and per team `.ics`" shape and DECISIONS 0004
("ticket prices from Ticketmaster Discovery only"); it changes only which
step produces the game list. Broadcaster is never populated — no licensed
source carries it — and every league's calendar note says plainly that its
own schedule was not used and why, rather than silently thinning out.

*Addendum 2026-11-14 (owner decision, Chelsea):* light reads of thepwhl.com's
team and ticket pages are allowed, never its schedules. An agent or the
maintainer may now and then fetch a PWHL team's home page or ticket page, with
an honest user agent and only while robots.txt allows it, to confirm a team's
name or check an official ticket link (0019, 0041). Nothing read there is
published as data, and its schedule pages and the HockeyTech feed stay unused:
`docs/LICENSES-AND-ATTRIBUTION.md`'s PWHL verdict is unchanged for them. This
is an owner risk decision about the terms' clause (xi), not a licence.

## 0007 — Domain: nexthomegame.com (2026-09-14)

[moved to private strategy notes] This resolves the domain
half of 0005; the product's display name is unchanged (still
`womens-sports-calendar (working name)`, README.md) and remains open
separately.

Not registered yet — that is an owner step (registrar, DNS, GitHub Pages
custom-domain configuration, `SITE_BASE_URL` repo variable), not done here.
*Status, 2026-09-17:* registered 2026-09-14 and live on GitHub Pages; see
README "Where it runs" for what is still open (www record, HTTPS
enforcement).
Placeholder `calendar.chelseakr.com` references in the pipeline's default
`--base-url`, CI, and docs are updated to `https://nexthomegame.com`
accordingly; production behavior does not change until the repo variable is
actually set and DNS points at GitHub Pages.

## 0008 — Fourth tracked league: AUSL, not all of Athletes Unlimited (2026-09-14)

AUSL (Athletes Unlimited Softball League) is added as a tracked league, same
Ticketmaster-only pattern as WNBA/NWSL/PWHL: six team names hand-authored
into `pipeline/src/wsc_pipeline/config.py`, no league schedule feed read. Per
`docs/LICENSES-AND-ATTRIBUTION.md`'s 2026-09-14 addendum, licensing was never
the blocker (AUSL's own site fails the same test every league's does, and
was already failing it under the generic "Athletes Unlimited" entry) — the
real gap was that "Athletes Unlimited" is a four-sport brand, and only its
softball property has fixed, season-long team franchises to keyword-search
for. AU's other three disciplines (basketball, lacrosse, volleyball) use a
single-host-city season with teams re-drafted weekly by rotating captains,
with no stable team name to configure, and remain untracked for that
structural reason. `LEAGUES_EXAMINED_NOT_INCLUDED`'s "Athletes Unlimited"
entry is renamed accordingly to name only those three disciplines.

## 0009 — Validate Discovery API keyword-search results against the event's own participants (2026-09-16)

A production bug (NWSL's "Angel City" team page showing a WHL hockey game,
"Everett Silvertips vs Tri-City Americans" at "Angel Of The Winds Arena")
showed that Discovery API's `keyword` search is a broad full-text match, not
an exact team/attraction-name match — it matches on venue names and other
metadata, not just who is actually playing. `classificationName=Sports`
(already in place since 0006) only narrows the segment; it does nothing
against a wrong sport within Sports, or a same-sport wrong team (confirmed
separately live: a "Bay FC" search also returned a real match between two
unrelated clubs, "Tampa Bay Sun FC" and "DC Power FC").

Every raw Discovery API result is now checked with
`normalize.team_is_participant()` before being trusted: the event's own name
and `_embedded.attractions` (never the venue) must contain the searched
team's name as a contiguous phrase, in either direction (so a real
Ticketmaster shorthand like "Mystics" still matches "Washington Mystics",
without accepting a same-city, different-team collision like "Minnesota
Timberwolves" for "Minnesota Frost"). A result that fails is dropped, not
published, and counted per team in the coverage report (`teams with
mismatched events`) so the exclusion is visible rather than silent. Checked
against a full pull of nexthomegame.com's live production data
(2026-09-16): 140 of 304 published games across all four leagues were
false-positive keyword matches (wrong sport, wrong team, or non-sporting
events -- horse racing, MMA, concerts) and are now excluded; the 2
legitimate abbreviated-name games in that pull still pass.

Known residual gap: two teams in different leagues/sports that share an
identical or near-identical name (a hypothetical NWSL "Utah Royals" vs
MLB's "Kansas City Royals") could still collide on the "Royals" phrase
alone. Closing that fully needs a verified sport/genre check using
Discovery API's per-event `classifications` field — not added here because
its exact genre taxonomy values were not confirmed against a live call in
this session (see PR description), and guessing at that string risks
silently returning zero results for a team, which is worse than the residual
gap it would close.

## 0010 — Fifth tracked league: NCAA women's basketball, Big Ten only (2026-09-16)

NCAA women's basketball is added as a tracked league, same Ticketmaster-only
pattern as WNBA/NWSL/PWHL/AUSL, scoped to the Big Ten's 18 teams for the
2026-27 season. Per `docs/LICENSES-AND-ATTRIBUTION.md`'s 2026-09-16
addendum, the original 2026-09-13 "NCAA women's sports" entry bundled two
different things under one verdict: NCAA Content's own commercial-use ban
(real, but moot -- no league's own site is ever read, per 0006) and "no
unified feed across ~350 schools" (also moot under the same reasoning -- no
tracked league has ever had a unified feed). Neither was actually the
blocker once separated out.

What was actually checked before adding this league:

1. **Team identity is fixed**, unlike AU's non-softball disciplines -- a
   university's basketball program doesn't get re-drafted weekly. This was
   always true of NCAA basketball; the original entry didn't turn on it.
2. **NCAA/school trademark posture** (checked fresh, since this is the
   first governing-body-plus-member-institutions source examined): NCAA.org
   and a university athletics licensing page both restrict marks/logos and
   commercial reproduction of their own content, same shape as every other
   league -- moot, since neither is scraped. Naming a team in text (never
   its logo) to search and link to Ticketmaster is nominative fair use,
   the same legal footing every existing tracked-league team name already
   stands on.
3. **Ticketmaster coverage, verified empirically, not assumed.** Six Big
   Ten programs spot-checked (Iowa, Ohio State, Indiana, Nebraska,
   Michigan, Rutgers) each have a dedicated Ticketmaster artist page
   titled "<School> Womens Basketball", several carrying real dated
   2026-27 events; South Carolina's own athletics department confirms
   Ticketmaster as its official single-game-ticket seller. This rules out
   the real risk that college tickets sell only through university box
   offices (Paciolan/Evenue systems exist alongside Ticketmaster, not
   instead of it).

Team names are suffixed "Womens Basketball" in `config.py` (e.g. "Iowa
Hawkeyes Womens Basketball") because, unlike a WNBA/NWSL/PWHL/AUSL city
franchise, a bare school nickname is shared across every sport that school
fields -- this matches Ticketmaster's own artist-page naming, not an
invented convention.

The Big Ten, not all ~350 Division I programs, is the starting scope: it is
the conference with the most direct positive coverage evidence gathered
here, not the only eligible one. The other ~332 programs and every NCAA
women's sport besides basketball remain in `LEAGUES_EXAMINED_NOT_INCLUDED`
-- not a licensing gap, just not yet scoped, same bucket as Unrivaled and
LOVB.

## 0011 — WPBL examined and not added: zero Ticketmaster coverage, not a licensing block (2026-09-16)

WPBL (Women's Pro Baseball League) — a real, currently operating
professional women's baseball league that began its inaugural season
2026-08-01, with four fixed city-franchise teams (Boston Hunters, New York
Heights, Los Angeles Queens, San Francisco Firebells) — was evaluated as a
further tracked league and **not added**.

Team-identity shape passed (fixed, season-long rosters, same as
WNBA/NWSL/PWHL/AUSL, unlike AU's redrafted disciplines). Licensing turned
out to be moot, same as every other league (DECISIONS 0006: no league's own
site is ever read) — and WPBL's own site is, if anything, the *least*
restrictive found in this whole survey: no Terms of Use page exists at all,
its Privacy Policy has no automated-access or commercial-use clause, and
its robots.txt is a permissive WordPress default. None of that matters,
because the actual blocker is structural and empirical: WPBL's own tickets
page names **TicketReturn** (ticketreturn.com), not Ticketmaster, as its
ticketing partner, and a direct Ticketmaster search for all four 2026 teams
plus the bare league name returned **zero results across the board** —
100% of the league checked, not a sample, confirmed 2026-09-16. This is a
clean, total absence (contrast the AUSL addition, DECISIONS 0008, where a
spot-check found real per-venue inventory before it was tracked). Adding
WPBL under the current Ticketmaster-only data model (DECISIONS 0006) would
ship team and league pages, and `.ics` feeds, that can never contain a real
game or price — the "absence rendered as a value" failure mode this
portfolio treats as a real defect elsewhere, not an acceptable degraded
state to ship on purpose.

Recorded in `docs/LICENSES-AND-ATTRIBUTION.md` §1 (WPBL entry) and §5
(summary table); `LEAGUES_EXAMINED_NOT_INCLUDED` in
`pipeline/src/wsc_pipeline/config.py` gets a WPBL entry alongside NCAA/
Unrivaled/LOVB. Nothing in `config.py`'s tracked `LEAGUES` tuple changes.
Re-check if WPBL ever signs with Ticketmaster or a future season adds
teams/venues that do.

## 0012 — Google Analytics 4 on the HTML pages; calendar feeds stay untracked (2026-09-17)

Supersedes 0002. Numbered 0012, not 0011: open PR #5 (WPBL) already uses
0011 on its branch and open PR #6 (USL W League) uses 0009, which main
already has, so 0011 is not free once #5 lands.

**Decision (owner, 2026-09-17):** Google Analytics 4 on every public site in
the portfolio, with privacy pages updated to match, chosen knowing it
reverses this product's recorded "none" posture (0002) and its "No account,
no tracking" copy. Property 554878764, web stream measurement ID
`G-YKGPZ76LVE`, provisioned 2026-09-17 with 14-month event-data retention
and Google signals disabled on the property itself.

What ships (`pipeline/src/wsc_pipeline/analytics.py`):

- **The ID is site configuration**, committed as
  `analytics.GA4_MEASUREMENT_ID` (it is public; every page that loads GA
  sends it to the browser). Empty means the build emits no GA at all: no
  `<script>`, no reference to Google, and the footer and `/privacy/` say the
  site runs no analytics. A malformed ID fails the build.
- **HTML pages only.** One inline loader in the `<head>` of every generated
  page: home, privacy, 404, every league and every team page.
- **GPC and DNT honoured by not loading GA at all.** When
  `navigator.globalPrivacyControl === true`, or Do Not Track is on
  (`navigator.doNotTrack`, `window.doNotTrack` or `navigator.msDoNotTrack`
  is `"1"` or `"yes"`), the loader returns before `dataLayer`, the gtag.js
  request, or any listener exists: no request to Google, no cookie.
- **Ads features off.** `gtag('config', …)` sets
  `allow_google_signals: false` and `allow_ad_personalization_signals:
  false`. Consent Mode v2 defaults deny `ad_storage`, `ad_user_data` and
  `ad_personalization` everywhere; `analytics_storage` is denied for the
  EEA, the UK and Switzerland (via `region`, 32 country codes) and granted
  elsewhere. There is no consent banner, so those defaults are never
  updated: visitors in those regions get no GA cookies, though gtag.js
  still sends Google cookieless measurement pings.
- **Production host only.** The loader also returns unless it is served from
  the base URL's own hostname, so local previews and CI's pa11y sweep (over
  127.0.0.1) never load GA or send hits to the real property.
- **Clicks are observed, links are not touched.** A click listener sends
  `ticket_click` (a link in `<main>` to a `ticketmaster.*` host) and
  `calendar_subscribe` (a `webcal:` link or a path ending `.ics`). Ticket
  links stay the plain URLs Ticketmaster publishes, never wrapped in a GA
  or other redirect.

  *Amended 2026-10-17 (with 0018's addendum):* `ticket_click` matches a
  link in `<main>` whose destination is any seller a "Buy tickets" link
  can go to (`sellers.ticket_host_names()`, since 0013: Ticketmaster, Live
  Nation, FEVO, AXS, SeatGeek), not only `ticketmaster.*`. For an
  affiliate link (an Impact tracking link) the destination is read from its
  `u` parameter, `link_url` and `link_domain` name that destination rather
  than the tracking host, and the event carries `affiliate: true`. While the
  Fanatics team-shop link exists (0018), a click on it sends `shop_click`
  with the same parameters. GA never wraps or rewrites a link.
- **Feeds untracked.** The `.ics` feeds and `data/*.json` (since 0024,
  `data/site.json` and the unpublished page records) are written
  without the ID and are byte-identical with or without it
  (`tests/test_analytics.py`); no tracking of any kind is added to a feed.

Where 0002 said "Affiliate revenue is plain URLs with an affiliate id, which
needs no script and no cookie on our side": still true of the affiliate
link itself. The analytics script and its cookies are a separate, measured
choice made here. Likewise 0001's "nothing leaves your browser" no longer
describes the pages (it still describes the feeds); 0001's static,
no-runtime architecture is unchanged.

`README.md`, the site footer, the index lede, the new `/privacy/` page
(linked from every footer) and the repo description were updated so no
"no tracking" / "no cookies" claim remains false.

*Addendum 2026-09-18 (owner decision, all four sites):* every footer carries
a public "Opt out of analytics" control, remembered per browser in
localStorage (`nexthomegame:analytics-opt-out` = `"1"`, never to be renamed)
and checked before gtag.js is requested. It toggles to "Opt back in", which
removes the flag, and `/privacy/` describes it. Opting out also sets
Google's `window["ga-disable-<ID>"]` property for the page it happens on.
It is a `<button>` rather than a link, because it changes a setting instead
of navigating, and it stays `hidden` without JavaScript, where GA never runs
either. The cookieless pings that EEA/UK/CH visitors' browsers still send
under denied `analytics_storage` are accepted as they are.

## 0013 — Calendar-first, no prices; each ticket link goes to the home team's seller (2026-09-17)

Owner decision, 2026-09-17. The site stops showing ticket prices and stops
promising them. It leads with the subscribable calendars instead.

Why:

- **The promise was empty everywhere.** The homepage, meta descriptions and
  social cards promised "the Ticketmaster price range before you click".
  The live build of 2026-09-17 had a price on 0 of 182 rows (about 105
  unique games): Ticketmaster Discovery returned no `priceRanges` for any
  of them. A promise that is empty on every row is the "absence rendered as
  a value" defect in the headline.
- **No other price source clears DECISIONS 0003 without contacting
  someone.** [moved to private strategy notes]
- **A price shown would have to be the all-in price** under 16 CFR 464.2.
  Ticketmaster's face-value ranges would not meet that.

What changes:

- **Pages carry no price anywhere:** no price column, no hero price, no
  price copy, no price in meta descriptions, social cards or the site
  JSON. Team pages put the subscribe block first.
- **Each game keeps one plain "Buy tickets" link** (`sellers.py`).
  - Where the home team's primary seller is known and is not Ticketmaster,
    the link goes to that team's page at that seller:
    - AXS: Las Vegas Aces, Los Angeles Sparks;
    - SeatGeek: Portland Thorns, Utah Royals, Minnesota Frost.

    Each entry records its evidence and the date it was checked. Per-game
    URLs there are unknown, so the link text names the seller and says it
    is that team's official seller.
  - Otherwise the link is Ticketmaster's event URL, labelled with the host
    it actually points to.
  - Oakland Soul (SeatGeek) is not a tracked team (USL W League is not
    added). AUSL's primary seller is the league's own ticketing, with
    StubHub as its marketplace, so AUSL keeps the event link for now.

  *Amended 2026-11-05 (owner decision):* 40 more teams whose main seller
  is not Ticketmaster are in the table, each with evidence checked
  2026-11-05:

  - Paciolan: 24 Big Ten and SEC schools (Illinois, Indiana, Iowa,
    Maryland, Michigan, Minnesota, Nebraska, Purdue, Rutgers, UCLA, USC,
    Washington, Wisconsin, Alabama, Arkansas, Auburn, Georgia, LSU,
    Mississippi State, Oklahoma, Ole Miss, Texas, Texas A&M, Vanderbilt);
  - AUSL: all six teams, on the league's own ticketing (this reverses the
    AUSL carve-out above);
  - Jump: Minnesota Lynx, Denver Summit, North Carolina Courage;
  - AXS: Dallas Wings, PWHL Las Vegas;
  - Tixr: Bay FC, Houston Dash;
  - SeatGeek: Racing Louisville;
  - SI Tickets: Gotham FC (the link is the club's ticket page, since SI
    Tickets has no Gotham team page);
  - Ticket Leader: Vancouver Goldeneyes.

  This changes link targets and team-page wording only. The pipeline still
  reads only Ticketmaster, so games sold only by these sellers still do not
  appear. Left out: Missouri and Connecticut Sun (ambiguous seller), and
  Montréal Victoire, Penn State and Oregon (their gaps are name matching,
  not sellers). Kansas City Current, Michigan State and Chicago Stars were
  dropped because their seller page could not be confirmed on 2026-11-05.
  The analytics matcher (`sellers.ticket_host_names()`) now names each
  seller host by its domain ("evenue", "tixr"), not its first label.

  *Amended 2026-11-05 (owner decision):* Missouri is in the table as
  "Ticketmaster Account Manager". The school sells only through its
  Account Manager store (`am.ticketmaster.com/mizzou`), which the
  Discovery API never returns: the live build listed 0 of its 17
  remaining home games. mutigers.com links that store and no
  ticketmaster.com event. A `Seller.contrast` field holds the words after
  "main ticket seller is <name>,": "not Ticketmaster" for every other
  entry, and for Missouri "a school store whose games Ticketmaster's
  public listings leave out", so no page says Ticketmaster is not
  Ticketmaster. The only seller named Ticketmaster allowed in the table
  is an Account Manager store on am.ticketmaster.com
  (`tests/test_sellers.py`). Missouri home-game links now go to that
  store instead of a Ticketmaster event listing, like every other entry.

  *Amended 2026-12-19 (owner decision, the follow-up 0051 named):* nine
  Big 12 schools are in the table as Paciolan, each with evidence checked
  2026-12-19: BYU, Colorado, Houston, Kansas State, Oklahoma State, TCU,
  Texas Tech, Utah and West Virginia. Each link is the store page the
  school's own athletics site links, read with a generic user agent after
  checking robots.txt, with any tracking parameters dropped. Kansas State's
  and Utah's stores answered with a bot check, so, as for Missouri, those
  two pages were not read; the school's link to them was. Texas Tech's is
  its all-sports store page (no women's-basketball-only page found), as for
  Texas A&M. Left out:

  - Arizona State: sundevils.com's single-game "Buy now" goes to a
    ticketmaster.com page, not its Account Manager store (that is for
    season-ticket holders), and that page lists its home games as "Sun
    Devil Women's Basketball v <opponent>". The gap is the search name,
    not the seller, so a row would misstate who sells the games.
  - Cincinnati: gobearcats.com's single-game link goes to its Account
    Manager store (am.ticketmaster.com/bearcats), but the Discovery API
    lists Cincinnati's home games (0051), so the Account Manager wording
    ("a school store whose games Ticketmaster's public listings leave out")
    would be false for it.
- **Links are plain, with no affiliate IDs.**
  `sellers.AFFILIATE_LINK_TEMPLATES` is the single place one would be added
  once [moved to private strategy notes]. The footer's disclosure is rendered from that same table,
  so it says "affiliate" exactly when a link is one. Today it says the
  links are plain and the site is not paid for them.

  *Amended 2026-10-13 by 0018:* SeatGeek links may carry the owner's Impact
  affiliate link once she sets it, with a "Paid link" label on each one.
  Every other part of this bullet still holds while that setting is empty.
- **The `.ics` feeds do not change.** They still carry the Ticketmaster
  event URL and the existing description line. A build from the same data
  on `main` and on this change produced byte-identical feeds.

  *Amended 2026-11-03 by 0024:* the feeds' "Tickets:" price line is gone,
  including "price not available from Ticketmaster".

Revisit if a price source passes 0003 with an all-in total price that
allows nightly caching, indexed display, and `.ics` redistribution.

## 0014 — USL W League examined, NOT added: Ticketmaster coverage fails, not licensing (2026-09-16)

USL W League was evaluated as a further tracked league, same
research-before-bytes process as every league above, and does not become a
tracked league. Per `docs/LICENSES-AND-ATTRIBUTION.md`'s 2026-09-16 entry
and addendum:

- **Licensing was checked and is moot**, exactly as for every tracked
  league: uslsoccer.com's Terms of Use (governing all USL Family
  properties, USL W-League named explicitly) ban automated commercial
  collection and limit Content to personal/non-commercial use, but this
  was never going to matter — the pipeline never reads a league's own
  site, only Ticketmaster by team keyword (0006).
- **The real blocker is Ticketmaster coverage, checked empirically.** The
  2026 season fields 96 clubs across 16 divisions — a much larger and more
  volatile roster than any currently-tracked league (WNBA 15, NWSL 16,
  PWHL 12, AUSL 6 teams). A 16-club spot-check spanning both
  pro-affiliated clubs (the best case for Ticketmaster coverage) and small
  independent clubs found **zero** clubs with a confirmed, correctly-scoped,
  current Ticketmaster listing. The three clubs with any Ticketmaster
  presence at all either had zero events listed or listed only their
  affiliated men's team's games — a worse failure mode than plain absence,
  since a naive keyword match could surface the wrong team's games under
  this product's women's-league label.
- **Two 2026 USL W League clubs (Racing Louisville FC, North Carolina
  Courage U23) share or nearly share a name with an already-tracked NWSL
  franchise**, a separate structural problem that would need its own fix
  even if coverage were otherwise solid.
- With 96 clubs and a uniformly negative sample, no scoped subset (the way
  NCAA scoped to Big Ten, or AUSL scoped to six franchises) presents
  itself. `config.py`'s `LEAGUES_EXAMINED_NOT_INCLUDED` gets a "USL W
  League" entry; `LEAGUES` is unchanged. Revisit only if Ticketmaster's own
  listings for these clubs change.

## 0015 — Calendar events carry an estimated end time, labeled as an estimate (2026-09-19)

Ticketmaster publishes a start time and never an end. An event with no
`DTEND` or `DURATION` ends the moment it starts (RFC 5545 §3.6.1), which some
calendar apps draw as a zero-length marker. The maintainer decided the feeds
should carry an estimated end rather than leave it out (issue #20).

- Each timed event gets a `DTEND` one assumed game length after its start.
  The length is per sport, in `config.GAME_DURATIONS` (basketball 2 h 30 min,
  soccer 2 h, ice hockey 2 h 30 min, softball 2 h), and a league can override
  it with `League.game_duration`. The values are rounded-up typical lengths
  chosen as defaults, not measurements; change them in one place.
- Every event with a `DTEND` says so in its description: "End time estimated;
  not published by the ticket source." `validate_ics` requires the line
  wherever a `DTEND` is written and a `DTEND` wherever the line appears.
- A sport with no entry in the table gets no `DTEND` at all, never a guessed
  one, and a test fails when a tracked league's sport has no entry.
- No `DTEND` is written for a game whose start time is not announced (0016).
- `DTSTAMP` is the build's fetch time, passed into `build_calendar`. There
  is still no `SEQUENCE` or `LAST-MODIFIED`: either would need the previous
  published data to compare against, and a value derived without it would
  change on every build for every event.

## 0016 — Games with a known date and no announced time are all-day calendar events (2026-09-19)

The README used to say games with no exact start were left out of the feeds
because "RFC 5545 has no clean TBD representation". It has one for a known
date with no time: a `DTSTART;VALUE=DATE`, which calendar apps draw as an
all-day event. On the live site most of the Big Ten women's basketball
schedule is time-TBA, so its feeds carried a handful of events (issue #18).
The maintainer decided to include these games.

- A game with a real date and no announced time (`time_tba`, or no instant and
  no local time) is an all-day event on its local date. Its summary ends with
  " (time TBA)" and its description says the time is not announced. It has no
  `DTEND` and no "end estimated" line (0015), and no time is shown or implied.
- Its UID is `tm-<event id>@...` like every event's, so when Ticketmaster
  lists the time it is the same event with a date-time start and a subscriber's
  calendar can update it in place. **How Apple, Google and Outlook calendars
  treat a change from an all-day start to a timed one under the same UID has
  not been tested.**
- A `time_tba` game is never published as a timed event, even when
  Ticketmaster sends a placeholder `dateTime` with it (`normalize.feed_start`).
- A game with no date at all (`date_tbd`) stays out of the feeds, and the
  page still says why. A game with a local time but no exact instant also
  stays out, as before.
- The page's `in_calendar_feed` and the feed read the same rule, so they
  agree, and `validate_ics` fails on any game whose feed entry shows a time
  its page says is not announced.

## 0017 — A team's slug, display name and search names are separate; how to rename a team (2026-09-19)

A team's name used to do four jobs at once: its URL slug, the keyword sent to
Ticketmaster, the name pages and calendars show, and the text that recognizes
it in an event. Renaming it moved its page and its calendar feed URL, and a
static host cannot redirect an `.ics` request, so every subscriber to the old
URL would have got a 404 and quietly stopped receiving games. `Team` in
`config.py` now has one field for each job, and each optional one defaults to
the old behavior, so a team that sets none of them publishes exactly what it
always did.

| Field | Job | Default |
| --- | --- | --- |
| `slug` | the URL segment of the page, the feed (`/ics/<league>/<slug>.ics`) and the data file | derived from `name` by `_teams()` |
| `name` | the Ticketmaster keyword | required |
| `display_name` | what pages, calendar names and link text show | `name` |
| `search_names` | extra names to search for and to accept as this team in an event | none |
| `former_slugs` | slugs the team used to have | none |

**Renaming a team (say "PWHL Detroit" becomes "Detroit Foxes"):**

1. Do not change `slug`. Write the team as `Team(slug="pwhl-detroit",
   name="Detroit Foxes", display_name="Detroit Foxes", search_names=("PWHL
   Detroit",))`. The slug keeps the feed URL, the page URL and every
   subscriber's calendar exactly where they are. `name` moves to the new
   Ticketmaster keyword; `search_names` keeps the old name searched, and
   accepted in event names, for as long as Ticketmaster still bills games
   under it (each search name is one more request per build, counted in the
   crawl budget). Drop it once no listing uses the old name.
2. If the URL itself must change as well, set the new `slug` and put the old
   one in `former_slugs`. The build then writes the same feed, byte for byte
   (same UIDs), at the old path, and a small noindex notice page at the old
   page path that points to the new one. The sitemap lists the current slug
   only. `make validate-ics` checks the two feeds are identical, and
   `make validate-seo` does not count the notice page as a second listing.
   Keep every former slug published for as long as anyone might still
   subscribe to it: there is no way to see who does.
3. `tests/test_team_identity.py` pins every slug published on 2026-09-19 and
   the UIDs of the fixture site's feeds. It fails if a published slug changes
   or disappears, which is what changing `name` on a team that derives its
   slug from it would do. Add a new team's slug to `PUBLISHED_SLUGS` the day it
   first publishes.
4. `check_registry()` refuses, at import, a slug or former slug used twice in
   a league or that is not a plain URL segment, so one team's feed can never
   silently overwrite another's.

Nothing was renamed by this change, and no current slug, feed path or UID
moved: a build of the fixture site before and after is byte-identical (237
files). Whether the four PWHL working names ("PWHL Detroit", "PWHL Hamilton",
"PWHL Las Vegas", "PWHL San Jose") have real names yet has not been checked.

## 0018 — Affiliate links allowed: plain links only, a label on each, ids held by the owner (2026-10-13)

*Amended 2026-11-03 by 0024: while Ticketmaster is the data source, both
settings stay empty; the site earns only through Ticketmaster's own
affiliate program.*

**Decision (owner, 2026-10-13):** the site may carry affiliate links from two
programs on Impact: SeatGeek, and Fanatics. Both are off until she has been
approved and sets her own tracking link. This amends 0013's "Links are plain,
with no affiliate IDs" bullet and keeps the rest of 0013, including where each
game's "Buy tickets" link goes.

What it allows, and what it does not:

- **Plain links only.** An affiliate link is a static URL: her Impact
  tracking link with the destination in Impact's `u` parameter. No script,
  no pixel, no cookie on this site, no redirect through this site, and
  nothing in the link that varies by reader (no sub-ids, no click ids).
  0002's sentence still describes the links themselves: "Affiliate revenue
  is plain URLs with an affiliate id, which needs no script and no cookie on
  our side."
- **The ids are hers.** `sellers.SEATGEEK_IMPACT_LINK` and
  `sellers.FANATICS_IMPACT_LINK` are the only two settings, committed and
  empty. They are public (every rewritten link shows one), so they are
  committed like `analytics.GA4_MEASUREMENT_ID`, and a change goes through a
  reviewed pull request and the full test suite. Anything that is not the
  bare `https://<host>/c/<n>/<n>/<n>` shape fails at import. Nobody but
  her applies to a program, creates an account, or contacts anyone.
- **SeatGeek: only links that already go to SeatGeek.** The setting
  rewrites only the buy links whose seller is SeatGeek in
  `sellers.PRIMARY_SELLERS` (Portland Thorns, Utah Royals and Minnesota
  Frost home games, where SeatGeek is the team's official seller). Which
  seller a game links to never changes, no seller is added, and no
  resale marketplace is ever linked. The link text still names SeatGeek,
  not the tracking host.
- **Fanatics: a "Team shop" link on team pages only**, for the 25 WNBA and
  NWSL teams whose store page Fanatics lists in its own sitemap
  (`team_shops.py`, read 2026-10-12; no Fanatics page was fetched). With no
  Fanatics id there is no shop link at all, rather than an unpaid one: the
  site is a calendar, the link exists only to carry the id, and a plain
  link that later became paid would change meaning without changing how it
  looks. PWHL, AUSL, six WNBA and NWSL teams without a listed store, and
  NCAA (Fanatics sells whole-school stores, not women's basketball ones)
  get no shop link.
- **A label on every affiliate link.** Each one carries
  `rel="sponsored noopener"` and, right after it, a visible "Paid link"
  label. The FTC's "Endorsement Guides: What People Are Asking" says
  "Paid link" next to an affiliate link "should be an adequate
  disclosure" and that "the closer the disclosure is to your
  recommendation, the better"; a footer note alone would not be. The
  footer and `/privacy/` also say so, and the privacy page gains a "Paid
  links" section, all only while some link is actually paid.
- **No id, no change.** With both settings empty, every page, feed, data
  file and `style.css` is byte-for-byte what it was before this change: a
  build of the fixture site on `main` and on this change differed only in
  its fetch timestamps (239 files).
- **The feeds never carry an affiliate link.** The `.ics` feeds do not use
  `sellers.py` and stay byte-identical with the ids set
  (`tests/test_affiliate_links.py`).

Known gap (closed 2026-10-17, see the addendum below): the GA4
`ticket_click` event matched a link by its host (analytics.py), so it
counted a rewritten SeatGeek link only if her tracking host started with
`seatgeek.`, and the team-shop link sent no event.

The PR that first sets an id also moves `site.PRIVACY_UPDATED`, because
`/privacy/` changes with it; a test enforces this. The commission rate,
cookie window and any program restrictions are whatever her approved
contract says; they are recorded here when she has them.

*Addendum 2026-10-17: links Ticketmaster has already made paid, and the
click events.*

- **Ticketmaster can make a link paid without any setting here.** Per
  `docs/LICENSES-AND-ATTRIBUTION.md` §3, once an Impact publisher id is on
  the Ticketmaster developer account, Ticketmaster wraps every Discovery
  `event.url` in Impact tracking itself. Those URLs reached the feeds
  unchanged and would have been shown on the pages unlabelled. Now
  `impact.py` recognises an Impact tracking link by its
  `/c/<n>/<n>/<n>` path on any host (Impact's shared domains such as
  `pxf.io`, `sjv.io` and `evyy.net`, or a brand's own domain), or by a host
  on one of those shared domains (short links), and reads the destination
  from its `u` parameter.
- **Feeds:** a feed carries the decoded destination instead, byte for byte
  what it carries for the plain URL, or no ticket link at all when a
  tracking link names no plain destination (`normalize.feed_ticket_url`;
  never a guessed URL). `data/*.json`'s (since 0024, each page record's) `ticket_url` is that same plain
  address. `make validate-ics` now refuses any feed that carries a tracking
  link, so the nightly deploy cannot publish one.
- **Pages:** a wrapped Ticketmaster link is a paid link like a SeatGeek
  one: `rel="sponsored noopener"`, the "Paid link" label, and link text that
  names Ticketmaster, not the tracking host. The build checks its own games
  (`sellers.any_paid_buy_link`) and turns on the footer note, the privacy
  page's "Paid links" section and the label's CSS whenever a link is paid,
  not only when an id is set here. Which seller a game links to is
  unchanged.
- **Clicks (0012, amended):** `ticket_click` matches and reports the
  destination of a tracking link, whatever its host, with `affiliate:
  true`, and the team-shop link sends `shop_click` while it exists. GPC, Do
  Not Track, the footer opt-out and the production-host check apply as
  before; the feeds stay untracked.
- **Residual:** `/privacy/`'s "Updated" date (`site.PRIVACY_UPDATED`) is
  committed, so when Ticketmaster starts wrapping links and the privacy
  page gains its "Paid links" section, the date does not move by itself.
  The owner moves it in the pull request that follows the account change,
  as for her own ids.

## 0019 — A "Get tickets" link to each team's and league's official ticket page (2026-10-31)

**Why:** a game's "Buy tickets" link (0013) exists only while Ticketmaster
lists that game. Between seasons a team page lists nothing, and Search
Console (2026-10-21 to 10-29) showed that most of the site's impressions
were for teams in that state (WNBA "<team> schedule" and "schedule 2027"
queries). Those visitors still want to know where tickets are sold.

What ships (`pipeline/src/wsc_pipeline/official_tickets.py`):

- **One plain link per team and per league** to the page the team, school
  or league publishes for tickets, under a "Get <team> tickets" heading,
  whether or not a game is listed. 66 of the 67 tracked teams and 4 of the
  5 leagues have one (the Big Ten has none: each school sells its own).
- **Verified, never guessed.** Each URL is the one the league's or team's
  own site links (wnba.com/teams, nwslsoccer.com/tickets and /teams,
  thepwhl.com/en/tickets, theausl.com team pages, each school's athletics
  site), fetched on 2026-10-31 with HTTP 200 and a ticket page title. Each
  entry records where it was found. Rutgers has no link: its
  "TicketCentral" address now redirects to football tickets, and a guessed
  women's basketball address served a placeholder page.
- **Never a resale marketplace**, as 0018 requires.
- **Affiliate hook, empty.** `official_tickets.AFFILIATE_TEMPLATES` maps a
  destination host to a URL template with `{url}`. It is empty because no
  ticket affiliate program has been joined. While it is empty every link is
  the plain official URL. When the owner sets one in a reviewed pull
  request, only links to that host are wrapped, each gets
  `rel="sponsored noopener"` and the "Paid link" label, and the footer
  disclosure turns on (`sellers.affiliate_links_active`). That pull request
  also updates the privacy page's "Paid links" section, which names Impact
  today, and moves `site.PRIVACY_UPDATED`.
- **Clicks (0012, amended):** a click on one of these links in `<main>`
  sends `ticket_click` with `official: true`. It is matched by the section
  the link sits in, not by a list of URLs, so the inline script on every
  page stays the size it was (a URL list added about 3 KB per page and
  failed the page-weight budget). The privacy page now lists these links among the counted
  ones (`PRIVACY_UPDATED` moved to 2026-10-31).
- **Feeds unchanged.** The `.ics` feeds and the page data never carry these
  links (`tests/test_official_tickets.py`).

Revisit: re-check the URLs at the start of each league's season; team sites
move ticket pages between seasons.

## 0020 — An empty team page with an official ticket link stays in the index (2026-10-31)

**Supersedes part of** the empty-page rule of 2026-10-22 (pull request #58,
recorded in the CHANGELOG, not here): "a league or team page whose build
checked Ticketmaster and found no listed game is `noindex` and left out of
`sitemap.xml`". That rule still holds for every league page and for a team
page with no verified official ticket page. It no longer holds for a team
page that has one (0019).

**Why:** Search Console for 2026-10-01 to 10-30 gave the site 509
impressions. 133 of them went to pages that #58 had just made `noindex`
because they listed no game: 132 to 16 empty WNBA and AUSL team pages and 1
to the AUSL league page. The largest was the Phoenix Mercury page, at an
average position of 8.7 for "phoenix mercury schedule 2027" (12
impressions). Those pages were ranking for what fans search between
seasons. #58 assumed an empty page had nothing to offer. Since 0019, an
empty team page links the team's own ticket page, which answers the
question most of those searchers have. The owner decided on 2026-10-31 to
put those pages back.

The rule (`site_data.kept_out_of_search`, used by both the page's robots
meta and the sitemap):

- A page that lists a game is indexed, as before.
- A **team** page that lists no game is indexed and in the sitemap when
  `official_tickets.team_page` has an entry for it. It is `noindex` and
  out of the sitemap when it has none (Rutgers today).
- A **league** page that lists no game stays `noindex` and out of the
  sitemap, whether or not it has a league ticket link. The decision covered
  team pages only. The validator accepts a breadcrumb that points from an
  indexed team page to its noindex, empty league page. (Amended by 0021: an
  empty league page with a league ticket link is now indexed too.)
- A build that fetched nothing marks no page empty, as before.

**An empty page still reads honestly.** Its title is "<Team> schedule",
with no season, "home games" or "tickets". Its description says "No games
are listed right now". The body says Ticketmaster lists no game, and it has
no SportsEvent markup. The "Get <team> tickets" link names the team's
official ticket page and claims no game.

**Enforced by** `validate_seo` rule 7. A noindex empty team page that links
an official ticket page fails. An indexable empty page that is not a team
page with that link fails. Both are tested, with controls, in
`tests/test_noindex_unlisted.py`.

**Effect on the live build of 2026-10-31 (commit 7727c3b):** 19 team pages
move from `noindex` to indexed and listed: 13 WNBA (Minnesota Lynx, Las
Vegas Aces, Indiana Fever, New York Liberty, Washington Mystics, Dallas
Wings, Portland Fire, Chicago Sky, Los Angeles Sparks, Phoenix Mercury,
Toronto Tempo, Connecticut Sun, Seattle Storm) and all 6 AUSL teams. The
sitemap grows from 56 to 75 URLs. No page that is indexed today leaves the
index. The AUSL league page stays `noindex`.

Revisit: if Search Console shows these pages losing position or being
reported as "soft 404", or if the AUSL league page should follow its
teams back into the index.

## 0021 — An empty league page with an official league ticket link stays in the index (2026-10-31)

**Amends** 0020, which kept every empty league page `noindex`.

**Why:** the owner decided on 2026-10-31 that a league page should follow
the same rule as its team pages. An empty league page that links the
league's own ticket page (`official_tickets.league_page`; AUSL's is
theausl.com/tickets/) answers the same between-season question an empty
team page does. In the October Search Console data cited in 0020, the empty
AUSL league page drew 1 impression.

The rule (`site_data.kept_out_of_search`) is now one rule for both kinds of
page: a page that lists no game is indexed and in the sitemap when it links
a verified official ticket page (the team's for a team page, the league's
for a league page), and `noindex` and out of the sitemap when it does not.
Big Ten women's basketball has no league ticket page (each school sells its
own), so its league page stays out whenever it lists no game.

**The breadcrumb relaxation of 0020 stays.** No page on the 2026-10-31 live
build needs it, because the AUSL league page is now indexed. But when the
Big Ten lists no game (between seasons), its league page is `noindex` while
17 of its 18 team pages are indexed through their schools' ticket pages, and
their breadcrumbs name the league page. The validator now accepts a noindex
breadcrumb target only when it is a league page that lists no game and links
no official ticket page.

**An empty league page still reads honestly.** Its title and heading carry
no season ("AUSL schedule"). Its meta description now says "No games are
listed right now", as an empty team page's does, instead of promising
dates, times and venues. The body says Ticketmaster lists no game, and it
has no SportsEvent markup.

**Enforced by** `validate_seo` rule 7, both ways: a noindex empty page that
links an official ticket page fails, and an indexable empty page that links
none fails. Tested, with controls whose sabotage is asserted to apply, in
`tests/test_noindex_unlisted.py`.

**Effect on the live build of 2026-10-31 (commit 7727c3b):** one league
page changes state. The AUSL league page (0 games listed) moves from
`noindex` to indexed and listed, so the sitemap grows from 75 to 76 URLs
on top of 0020. WNBA (1 game), NWSL (10), PWHL (122) and Big Ten (223) list
games and stay indexed. No indexed page leaves the index.

Revisit: if Search Console reports the AUSL league page as a "soft 404", or
if the Big Ten publishes a league-wide ticket page.

## 0022 — Candidate leagues are measured by a manual, counts-only workflow (2026-11-02)

**Why:** the next league to add (another women's college basketball
conference, Major League Volleyball, Unrivaled or LOVB) depends on how many
upcoming events Ticketmaster lists for it and how many of them the site can
attribute to a team. That needs the Discovery API key, which exists only as
the `TICKETMASTER_API_KEY` Actions secret. Running `pages.yml` to get it would
deploy. The owner approved on 2026-11-02 a separate, read-only measurement
workflow that uses the secret inside GitHub.

The decision:

- `.github/workflows/measure-leagues.yml` runs only on `workflow_dispatch`,
  with `contents: read`, no write token, no deploy, no write to the
  repository or Pages, pinned actions and a 30-minute timeout.
- `pipeline/src/wsc_pipeline/measure_leagues.py` runs the site's own search
  and attribution code (`build._search_team`, `team_is_participant_as_any`,
  `normalize_event`, `site_data.tracked_team_is_home`) on candidate rosters
  kept in that module, not in `config.LEAGUES`. Nothing is published.
- It writes counts only (per candidate and per team: events returned,
  attributed, upcoming, home games, truncated) to the job summary and a
  `league-measurement` artifact kept 30 days. No event name, id, URL, venue
  or price is written. A failed fetch is shown as "failed" and fails the run
  after the counts are written; a team with no confirmed name (four MLV 2027
  expansion teams) is shown as not measured. Neither is ever shown as 0.
- Rate limits: the existing client's 1 request a second and 429 backoff, plus
  a cap of 1,500 requests a run, inside the 5,000 a day the nightly build
  shares.

**Known limits of the numbers:** the college keywords follow the Big Ten
pattern (0010) and were not checked against Ticketmaster artist pages first,
so a team with 0 returned may have the wrong keyword. The college candidates
also drop "<direction> <school> women's basketball" and Arkansas-for-Kansas
games, which the Big Ten teams do not do today; a conference that is added
should carry the same exclusions. Unrivaled uses its 2026 clubs, because the
2027 rosters were not announced on 2026-11-02.

Revisit: remove the workflow once a league has been chosen, or keep it for
the next candidate.

## 0023 — Sixth tracked league: SEC women's basketball (2026-11-02)

**Decision (owner, 2026-11-02):** add only the top-ranked candidate from the
0022 measurement, and wait before adding another.

**Why the SEC.** The 0022 run of 2026-11-02 (run 41571451396) counted
upcoming events the site's own code would attribute to a team: SEC 197 (14 of
16 teams), Big 12 176 (15 of 16), ACC 115, Big East 64, Major League
Volleyball 32, LOVB 1 and Unrivaled 0. College team pages are also the site's
best search pages: in Search Console for 2026-10-03 to 11-01, Big Ten women's
basketball pages averaged position 10.1, against 17.6 to 46.0 for the pro
leagues.

**What ships,** the Big Ten pattern (0010) with the same 16 schools the
measurement used:

- `config.LEAGUES` gains `ncaaw-sec` ("SEC women's basketball", short name
  "SEC"). Each keyword is "<School> <Mascot> Womens Basketball" with the
  title name "<School> women's basketball". Pages, `.ics` feeds, the Atom
  home-game feed, data files and sitemap entries come from the existing
  code, unchanged. A team page now says "the school's official ticket page"
  for any `ncaaw-` league, not only the Big Ten.
- **Keyword fixes the measurement exposed,** each re-measured on this branch
  (the workflow can be dispatched on a branch; runs 41572551780,
  41572999452, 41573136146 and 41573687756, counts only):
  - "Women's" and "Womens" are now the same word to the participant check
    (`normalize._normalize_for_match` drops apostrophes). Ticketmaster names
    Tennessee "Tennessee Lady Volunteers Women's Basketball" and South
    Carolina "University of South Carolina Gamecocks Women's Basketball"
    (their ticketmaster.com artist pages). Attributed events went from 0 to
    21 for Tennessee, 8 to 23 for South Carolina and 5 to 24 for Florida.
    This applies to every league. It can only add matches where one side
    had an apostrophe, and no existing test needed a change for it.
  - Georgia is "Georgia Bulldogs Womens Basketball": "Georgia Lady Bulldogs"
    found 2 events and matched none; "Georgia Bulldogs" found 24 and
    matched 24.
  - Arkansas and Missouri keep their keywords. Probes of "University of
    Arkansas Women's Basketball", "Arkansas Lady Razorbacks", "Mizzou
    Tigers Womens Basketball" and "Mizzou Women's Basketball" added no
    attributed event. Ticketmaster lists only their away games today (6 and
    9), so neither shows a home game.
- **Stricter college exclusions (0022):** every SEC team excludes "<direction>
  <School> women's basketball" for North, South, Northern, Southern,
  Eastern, Western, Central, East, West, Middle (Middle Tennessee) and
  Southeast (Southeast Missouri) (`config.COLLEGE_DIRECTION_PREFIXES`). No SEC
  school is inside another's name the way Kansas is inside Arkansas, so no
  other collision is listed. The Big Ten teams are unchanged.
- **Official ticket links (0019),** fetched 2026-11-02 with HTTP 200, no
  redirect and a ticket page title, each on the school's athletics site
  (Texas A&M's on its ticket office's site): 15 of 16 schools. Georgia has none: georgiadogs.com's ticket links
  go to its Paciolan store, which answered 403, and to the Georgia Bulldog
  Club's home page, which is not a ticket page. Mississippi State, Oklahoma
  and Missouri sell through Paciolan or Ticketmaster Account Manager; their
  links are the athletics site's ticket page, as for the Big Ten. Texas A&M's
  is the 12th Man Foundation's ticket center, which runs its ticket office.
  There is no league ticket page; each school sells its own.
- **Indexing (0020, 0021), unchanged:** an empty SEC team page is indexed
  only with an official ticket link, so Georgia's page is `noindex` and out
  of the sitemap whenever it lists no game. The SEC league page has no
  ticket link, so it is indexed only while it lists a game.
- `measure_leagues.py` measures the SEC as `config.LEAGUES` ships it, so a
  later run checks exactly what the nightly build fetches.

**Measured on this branch (run 41573687756, 2026-11-03 03:41 UTC, 16
requests):** 243 upcoming attributed events, every one of the 16 teams with
at least one, 14 with home games (230 home games). Nightly cost: 16 more
Discovery requests, inside the 5,000 a day.

**Not verified until after merge:** the first nightly build is the first
time these pages, feeds and the apostrophe rule run on live data. The Big
Ten's count may rise where Ticketmaster writes "Women's"; that is not
measured here.

**Before the next league (Big 12 is next in line):** wait three weeks after
the first deploy, then check Search Console for the `/ncaaw-sec/` pages:
impressions, average position against the Big Ten's 10.1, and any "soft
404" or "crawled, not indexed" reports. Add the Big 12 only if SEC pages are
being indexed and shown.

Revisit: re-check the ticket links at the start of next season, and Georgia's
when its ticket page can be fetched.

## 0024 — Earn only through Ticketmaster's own affiliate program; no bulk event JSON; no price line in feeds (2026-11-03)

**Decision (owner rule, recorded 2026-11-03 from the data-license audit of
that date):** while the Ticketmaster Discovery API is the site's data source,
Next Home Game may earn money only through Ticketmaster's own affiliate
program. The SeatGeek and Fanatics hooks that 0018 added stay empty.

**Why.** Every game on the site comes from the Discovery API (0006). Its
terms (https://developer.ticketmaster.com/support/terms-of-use/, "Last
Updated: June 27, 2023", re-read 2026-11-03):

- prohibit any use that would "derive revenues from the use or provision of
  the Ticketmaster API", "except as set forth below", and nothing follows
  below;
- say "Ticketmaster may terminate the license at any time for any reason";
- license the API on a "non-sublicenseable" basis, for Event Content
  "owned by the organizers and/or Ticketmaster", which may be stored only
  "for reasonable periods in order to provide the service".

The FAQ (https://developer.ticketmaster.com/support/faq/) describes the
sanctioned route: the Impact affiliate program, whose tracking is
"automatically applied to your links" once a publisher id is on the
developer account (`docs/LICENSES-AND-ATTRIBUTION.md` §3). A SeatGeek ticket
link or a Fanatics shop link that pays this site, on pages built from
Ticketmaster Event Content, is the case the revenue clause is most likely
aimed at. Losing the key would end the product, because no league's own
schedule passed licensing.

**What this changes:**

- **Affiliate links (amends 0018).** `sellers.SEATGEEK_IMPACT_LINK` and
  `sellers.FANATICS_IMPACT_LINK` stay `""`, and `official_tickets.py`'s
  `AFFILIATE_TEMPLATES` stays empty. A pull request that sets any of them
  is out of bounds until Ticketmaster agrees in writing, or until no page
  that carries the link shows Ticketmaster Event Content. A Ticketmaster
  event URL that Ticketmaster itself wraps in Impact tracking (0018's
  addendum) is the allowed case and is labeled as before.
- **No bulk event JSON.** The build no longer publishes
  `data/<league>.json` or `data/<league>/<team>.json`; together they were a
  machine-readable copy of every listed event (id, name, teams, venue
  street and postcode, times, URL), which is more than providing the
  service. The pages, the `.ics` and Atom feeds are the service. Each
  page's payload is still written, to `dist-records/` beside the site
  (`site_data.records_dir`), for the validators and tests, and is never
  deployed. `data/site.json` stays: per-league counts and the fetch time,
  no event; the freshness alarm (ADR 0003) and `llms.txt` read it.
  `make validate-ics` now refuses a build whose `data/` holds anything
  else, so the nightly deploy cannot publish one again.
  - Before the change, nothing on the site or in the repository read those
    files except the publish guard (ADR 0006), which read the live team
    files to compare a build with the last publish. It now reads the live
    team calendar feeds (`ics/<league>/<team>.ics`) instead: the same
    games, which `validate_ics` already holds equal to each page's list, by
    UID, start, all-day date and STATUS. The first build after this change
    compares against the feeds already live, so the guard has no gap.
  - Not checked: who else fetched the files. GitHub Pages keeps no access
    log, and GA4 runs only on HTML pages. The README never offered them as
    an API, and no other repository in the portfolio reads them.
- **No price line in the feeds (amends 0013's "The `.ics` feeds do not
  change").** Every event said "Tickets: price not available from
  Ticketmaster" (342 events in `ics/all.ics` on 2026-11-03): absence printed
  as a value, against 0013's decision to stop promising prices. The line is
  gone, and so is the priced form, which 0013's all-in price reasoning
  rules out for the feeds as much as for the pages. `make validate-ics`
  refuses an event description that mentions a price or its absence.
- **"Not affiliated" on every page.** The footer now opens with the Atom
  feeds' sentence, from one constant (`feeds.INDEPENDENCE_LINE`): "Next Home
  Game is independent and is not affiliated with any league, team or
  Ticketmaster."

Revisit when Ticketmaster changes its terms, when a second data source
passes 0003, or if Ticketmaster agrees in writing to other affiliate links.

## 0025 — A team page opens with its next home game, in the name fans search (2026-11-04)

**Why:** Search Console (2026-10-21 to 11-03) put the Big Ten team pages at
an average position of about 9.5, and the USC page earned clicks. Their
titles, descriptions and headings already use the name fans type ("USC
women's basketball", `Team.title_name`, #59, #63, #65), but the body opened
with the Ticketmaster keyword and the league's registry name: "Every USC
Trojans Womens Basketball (NCAA Women's Basketball (Big Ten)) game
Ticketmaster lists...". The next home game, which is what the page is
searched for, came only after the subscribe block.

**What changes (`site._team_lede`):**

- The lede's first sentence is the next listed home game (the same game the
  "Next home game" section shows): opponent, venue and city, date, and the
  start in the venue's time zone. "The next USC women's basketball home
  game is against Utah State Aggies at Galen Center in Los Angeles, CA, on
  Sunday, November 8, 2026, at 5:00 PM PST."
- **The name** is `title_name_for` (the team's `title_name`, else its shown
  name), and the league link says the league's `short_name` ("Big Ten",
  "SEC"; "WNBA" and the others are unchanged). The opponent is
  `_opponent_label`, which the meta description already uses. No new names
  or nicknames were written; a team with no `title_name` keeps the name it
  had. The Ticketmaster keyword still names each game in the hero, the
  table and the feeds.
- **Absence is said, not filled in.** A part Ticketmaster did not publish
  is left out (no opponent, no venue) or said in words ("start time not
  announced yet", "its date is not announced yet"). With no home game
  listed: "Ticketmaster lists no upcoming <team> home game as of <date>.",
  and with no game at all, "...game, home or away, as of <date>.". The date
  is the UTC date of the build's Ticketmaster read, the one the freshness
  note gives; with no recorded read time it says "right now". A build that
  did not fetch says what the page lists and nothing about games.
- The second sentence keeps what the lede said before, in the same name:
  every game listed for the season, with ticket links and the "Home" mark,
  each only when the page backs it.
- Nothing else moves: no title, description, heading, structured data,
  feed or block order changes, and no price appears (0013). The team-order
  goldens were re-rendered for the lede only.

**Enforced by** `tests/test_team_lede.py`, including a control that the
no-home-game check rejects a blank, "TBD", raw-keyword or undated
sentence, and a check over every team page of the fixture-site build.

Revisit if Search Console shows the team pages losing position after
Google recrawls them, or if a league adds teams whose `title_name` is not
what fans search.


## 0026 — Event listings, ticket products and men's games are not a team's games (2026-11-05)

**Why:** The 2026-11-05 quality audit found three kinds of Ticketmaster
listing shown as one of a team's games. "MarketBeat Invitational Women's
Basketball" put Nebraska's tip-off at 1:00 PM CT, the event's start and
another game's slot (Nebraska plays Kansas at 3:30). Vanderbilt's Dec 18
was listed twice: under "The Bad Boys Mower Series: Women's College
Basketball Doubleheader" at 5:00 PM CT, Tennessee and Baylor's slot, and
under its own Belmont listing (time TBA). Tennessee's first "upcoming" row
was "Tennessee Volunteers Women's Basketball Season Tickets", dated Sep 21,
and Penn State's next game was "Pittsburgh Panthers Mens Basketball vs. Penn
State Nittany Lions Womens Basketball".

**What changes (`listings.py`, applied in `build.build` after the fetch):**

- A listing whose name says it is a ticket product (season tickets, ticket
  or flex plans, parking, suites, deposits, packages, passes, memberships,
  gift cards; whole words) is left out.
- A listing that names a men's team ("Men's"/"Mens" on a matchup side, or
  in a name with no matchup and no women's word) is left out. Every tracked
  league is a women's league.
- An event listing (no "A vs B" in its own name) is left out of a team's
  page and feed when the same team has its own matchup listing at the same
  venue on the same local date. The matchup listing stays, with its own
  time or "time TBA".
- Any other timed event listing keeps the event's start, labeled on the page
  and in the feed's SUMMARY as "(event start; game time not listed)", with a
  DESCRIPTION note. `validate_ics` holds every feed to its page's label.
- Each listing left out is named in COVERAGE.txt. Whole listings are dropped
  and none is rewritten, so every game that stays keeps its UID.

Ticketmaster's `classifications` were not used: their values for these
listings have not been read from a live response (0009 declined to guess
them for the same reason), and the event names carried every case measured.
A team's own game time inside an event listing (its `info` text, say) is not
parsed: no live sample of that text has been read.

**Enforced by** `tests/test_listings.py`, built from the live listings of
2026-11-05, with controls for a matchup on another day or venue, real games
that look like products, and a feed that drops the label.

Revisit if Ticketmaster lists a single game under a name with no matchup,
or if a tracked team's own name ever contains one of the product words.

## 0027 — Played games stay in the feeds for 120 days; changed events carry SEQUENCE and LAST-MODIFIED (2026-11-05)

**Why:** The 2026-11-05 quality audit found no event before Nov 5 in any of
the 90 live feeds: Ticketmaster drops a game from its listing once it starts,
the feeds mirrored that, and a subscriber's calendar lost each game the night
after it was played (Tennessee–Duquesne Nov 2, Michigan State–Valparaiso
Nov 3, Oregon–Hawai'i Nov 2). Fans use the calendar as a record of the
season. Chelsea approved keeping them (decision D9).

**What changes (`history.py`, applied in `build.build`):**

- **Kept, as published.** A feed writes again an event its previous publish
  carried when Ticketmaster no longer lists the game at all, the game has
  started (an all-day game: its date is over), it started no more than
  `KEEP_PLAYED_DAYS` (120) days ago, and its event id is not in
  `REMOVED_EVENTS`. The VEVENT is copied as it was, with only DTSTAMP set to
  tonight's fetch: same UID, summary, times, location, ticket link,
  description, STATUS, SEQUENCE and LAST-MODIFIED. No score or result is
  added, and nothing is re-derived. A game Ticketmaster still lists but a
  rule here leaves out is never kept: the test is Ticketmaster's listing.
- **Canceled and postponed stay marked.** A game that was "Canceled: " with
  STATUS:CANCELLED, or "Postponed: " with STATUS:TENTATIVE, when it was
  last listed is kept exactly so. A delisted game that has not started is
  not kept (it may be off); the publish guard (ADR 0006) still judges those.
- **Every feed keeps its own.** Team feeds keep from the live team feeds,
  league feeds from the live league feeds (six more small requests a
  night), and `all.ics` keeps the league feeds' kept events, byte for byte,
  first league first, as it does for listed games.
- **An unreadable previous feed refuses the build.** The live feeds are the
  only copy of the played games they keep, so a team or league feed that
  existed but could not be read (a request error, a status other than 200
  or 404, or a body that is not a fetched feed) refuses the build for its
  league (`guard.UNREADABLE_RULE`). Nothing is written, the live feeds stay
  up with their kept games, and the next run that can read them publishes.
  A 404 is a new feed with nothing to lose. A dated league override in
  `PUBLISH_GUARD_OVERRIDES` accepts the loss. Before this, an unreadable
  previous publish never blocked (ADR 0006).
- **Old non-game entries are not kept.** A kept entry whose name says it is
  a ticket product or names a men's team (`listings.name_says_not_a_game`,
  the name rules of DECISIONS 0026) is dropped, for entries published
  before those rules.
- **Revisions.** A listed game is compared with its previous publish. A new
  start, end or STATUS raises SEQUENCE by one (RFC 5545 3.8.7.4); any
  change to those, SUMMARY, LOCATION or URL sets LAST-MODIFIED to the
  fetch time; an unchanged event keeps both as published. A game first
  published tonight gets LAST-MODIFIED now, but only when every previous
  feed was read: otherwise no LAST-MODIFIED is written for it, since a
  guessed date would be absence shown as a value. SEQUENCE 0 is left off
  (the RFC default). The UID never changes.
- **The pages do not change.** Team and league pages still show only what
  Ticketmaster lists now, with ticket links; a played game has neither a
  ticket to sell nor a fresh listing to show. The record beside each page
  names its feed's kept games (`kept_played_in_feed`, never deployed, and
  outside the sitemap fingerprint, so lastmod does not move).
- **Size.** On 2026-11-05 `all.ics` held 591 events in 400 KB (about 650
  bytes an event; 36 KB gzipped), 557 of them starting within 120 days. A
  feed now holds about one season's window: if all 557 are played and
  kept, `all.ics` around 2027-03-05 carries them plus whatever is listed
  then, about 360 KB more than an upcoming-only feed.

**Enforced by** `validate_ics` check 13 (a kept event is named in its page
record and not also listed, has started, is inside the window, is not a
removed event, and still carries the marker and note of its STATUS) and
`tests/test_keep_played_games.py` (two and three builds in a row over a mock
transport, the window edges, canceled games, removals, unreadable team and
league feeds with a readable control, and a control for each validate_ics
refusal).

Revisit if a subscriber asks for upcoming-only feeds (a separate feed, not
a change to these), or if Ticketmaster's storage term is read more narrowly
(docs/LICENSES-AND-ATTRIBUTION.md, Storage).

## 0028 — Probe names for candidate teams with no listed home game; softball candidates (2026-11-05)

**Why:** the measurement runs of 2026-11-03 and 2026-11-05 (0022) found Big
12, ACC and Big East teams whose keyword search returned events but whose
pages would list no home game (Big 12: 9 of 16 teams with one). That may be a
wrong keyword rather than missing inventory, as Georgia and Tennessee were
for the SEC (0023).

The decision, measurement only (nothing new is fetched by the nightly build
or published):

- `measure_leagues.py` builds its college candidates with config's own
  `_college_team`, so they exclude every `COLLEGE_DIRECTION_PREFIXES` entry.
  Its private copy of that list lacked "Middle" and "Southeast".
- Probe names (`search_names`, plus `other_mascots` "Cowboys" and "Red
  Raiders") for Arizona State, Iowa State, Cincinnati, BYU, Oklahoma State,
  TCU, Texas Tech, Clemson, Miami, Butler, Providence and St. John's. None
  was read from a Ticketmaster artist page; a run confirms or rules them out.
- SEC and Big Ten softball candidates (15 and 17 schools, keyword
  "<School> <Mascot> Softball"). They run only when named, never under
  "all", and not before about 2027-01-15.
- One run of `ncaaw-big-12,ncaaw-acc,ncaaw-big-east,mlv` makes at least 71
  requests (one per name searched and one per league keyword of 0032, more
  when a search pages, at most 5 pages each); "all" makes at least 130; the
  two softball candidates at least 32.

Revisit after the next run: keep the names that attribute games, drop the
rest, and copy the kept ones into config if that conference is added.

## 0029 — An empty WNBA team page names the season it waits for; seller-table descriptions match the body (2026-11-05)

**Why:** "phoenix mercury schedule 2027" was the site's top named query
(Search Console, 2026-10-21 to 11-04, position about 8), while the same
"<team> schedule" without a year ranked 60 to 95. The empty WNBA pages were
titled just "<team> schedule". Separately, #77 fixed the page body of a team
whose main seller is not Ticketmaster, but not its meta description: the
Minnesota Frost's still said "every home and away game" while the page said
Ticketmaster lists no Frost home game.

The decision (`site.py`):

- A WNBA team page with no listed game, in a build that fetched, is titled
  "<team> 2027 schedule: add it to your calendar" (or "<team> 2027
  schedule"), and its description says "Ticketmaster has not listed the
  2027 schedule yet". The year is the build's year, or the next year from
  October on (NEXT_SEASON_FROM_MONTH; the WNBA season is one calendar year
  and ends in October, assumed from the league's usual calendar). No year
  is shown for an unfetched build, for any other league, or once a game is
  listed (the usual season label from real dates takes over).
- A team in `sellers.PRIMARY_SELLERS` gets no year (its home games may never
  be listed here). With no game listed, its description names the seller,
  as the body does, and makes no calendar promise. With games listed but no
  home game, it says "listed games" and "No home game is listed", never
  "every home and away game".

**Enforced by** `tests/test_empty_team_titles.py` and
`tests/test_noindex_unlisted.py`; the Thorns goldens in
`tests/golden/team_order_*.html` were re-rendered for the new descriptions.

Revisit when the 2027 WNBA schedule is listed, or if the empty-page year is
ever shown beside a body that does not say the schedule is unlisted.

## 0030 — A game's SportsEvent names its teams as performers and its own Ticketmaster listing as the offer (2026-11-05)

**Why:** Google's Event structured data recommends `performer` and `offers`.
The markup had neither, so every SportsEvent drew those two warnings in the
Rich Results Test. Both facts are already on the page: the matchup line
names the two teams, and the "Buy tickets" link goes to the game's listing.

**What changes (`structured_data.py`, checked by `validate_seo.py`):**

- `performer` is the home and away teams, by the same names as `homeTeam`
  and `awayTeam`.
- `offers` is one `Offer` with only a `url`: the plain Ticketmaster event
  address (`ticket_url`, never an affiliate tracking link). It is there
  only when the page's "Buy tickets" link goes to that same listing.
- No `price`, `priceCurrency`, `availability` or `validFrom`. The page
  shows none of them (0013, 0024), so the markup cannot either.
  `validate_seo` rejects an Offer with any key besides `@type` and `url`.
- No Offer when the link goes to a home team's seller page (AXS,
  SeatGeek, a school box office, per `sellers.PRIMARY_SELLERS`). That page
  is the team's, not this game's.
- No Offer for a game Ticketmaster has cancelled. The page still links
  the listing, but there is nothing to buy, and the markup should not say
  there is.
- Nothing else moves. A game with no venue name, city and region still
  gets no SportsEvent at all, because Google requires `location`, and the
  site never fills a venue in. `eventStatus` still appears only when
  Ticketmaster says cancelled, postponed or rescheduled.

Not added: `endDate` (the feeds' end time is an estimate, 0015, and the
page shows none), `image`, `description` and `organizer` (the page has no
such fact). Google's event rich result is for pages about one event, so
these league and team schedule pages are still not expected to earn it.
This makes the markup more complete and keeps it true. It does not unlock
a new result.

**Enforced by** `tests/test_event_schema_offers.py`: required properties on
every emitted event, the Offer only on a game's own listing, controls for a
game with no venue, each Ticketmaster status code and a game with no URL,
and planted price, availability, wrong-game Offer, dropped Offer, swapped
performer and guessed status that `validate_seo` must reject.

Revisit if a page ever shows a price or an on-sale date, or if the site
gets one page per game.

**Amended 2026-11-06: a game with a published date and no published time
is an event too.** Chelsea approved event markup for every game with a
published date (AI-visibility decision D). Until now a time-TBA game got
no SportsEvent, though the page and the calendar feeds both list it on its
date.

- `startDate` is the exact local start with the venue's UTC offset when
  Ticketmaster publishes the time, as before.
- When the time is TBA, or Ticketmaster sent neither a time nor an
  instant, `startDate` is the local date alone (`2026-09-24`). That is the
  same all-day entry the feeds carry (`normalize.feed_start`). The
  placeholder instant Ticketmaster often sends with `timeTBA` is never
  used, and no time is filled in.
- A game whose time is published but cannot be placed in the venue's zone
  still gets no SportsEvent. A bare date would drop a time the source
  gave, and a guessed offset would invent one.
- A date-TBD game still gets no SportsEvent. Its placeholder `localDate`
  is never read as a date.
- Everything else is unchanged: location, performers, `eventStatus` only
  for cancelled, postponed or rescheduled, and the Offer url rules above.
  The affiliate link and its disclosure on the page are not touched.

`validate_seo` now accepts a date-only `startDate` only for a listed game
whose time is TBA or was never sent, and only on that game's local date. A
guessed time on a time-TBA game, a dropped time on a timed game, and the
date-TBD game's placeholder date each match no listed game and fail.
Enforced by `tests/test_structured_data.py` and
`tests/test_event_schema_offers.py`.

## 0031 — Another sport's listing is not a team's game; a mislabeled opponent loses only the wrong word (2026-11-05)

**Why:** On 2026-11-05 Texas's page said its next home game was "against
Northern Colorado Bears Football" (Ticketmaster event Z7r9jZ1AAZSFK, "Texas
Longhorns Womens Basketball vs Northern Colorado Bears Football", Nov 7 at
7:00 PM CT, Moody Center ATX). texaslonghorns.com lists that game as women's
basketball vs Northern Colorado, Nov 7 at 7:00 PM CT at Moody Center: a real
game whose opponent Ticketmaster named with the football team's name. No
rule in 0026 looked at a sport word, so a listing of another sport would
also have reached a women's basketball page.

**What changes (`listings.py`):**

- A listing whose name has a word of a sport other than the league's
  (football, baseball, volleyball, lacrosse, wrestling, gymnastics, and the
  tracked leagues' own sports: basketball, soccer, hockey, softball) is left
  out and named in COVERAGE.txt. "Football Club" is soccer, and in the NWSL
  "football" is never another sport.
- One exception: the tracked team's own side names the league's sport, and
  only the opponent's side ends in another sport's word. That is the team's
  game with a mislabeled opponent. It stays, with that last word taken off
  the opponent's side and the event name, everywhere (page, feeds, data
  file). COVERAGE.txt names each such listing. It keeps its event id, so its
  calendar UID does not change. This amends 0026's "none is rewritten" for
  this one case: one wrong word is dropped, and nothing is added or guessed.
- When the tracked side does not name the league's sport, or names another
  sport itself, the listing is left out: nothing in the name says whose
  game it is.

The Tennessee "Season Tickets" row seen the same day is 0026's ticket
product rule, merged in #80 after that night's build; it is not changed
here.

**Enforced by** `tests/test_other_sport.py`: the live Texas listing built
into a page and feeds, the Tennessee season tickets in the same build, other
sports' events and the tracked side's sport as controls, real games in the
NWSL and WNBA kept, and a sabotage control that turns the fix off and finds
"Northern Colorado Bears Football" back on the page.

Revisit if a tracked team's own name ever contains a sport word that is not
its sport, or if Ticketmaster's `classifications` are read from a live
response and can say the sport directly.

## 0032 — Measure tournament sessions by keyword before building for them (2026-11-05)

**Why:** the published Big Ten and SEC feeds end on 2027-02-28 and hold no
conference-tournament or NCAA-tournament listing. Tournament sessions name
no home team, so the nightly build's team search never finds them, and
`normalize.parse_event_name` and 0026 keep them off team pages. Whether
Ticketmaster lists the sessions at all is unknown. The winter content plan
(2026-11-05, decision D1, approved) says to measure first and build a
league-page section only if the sessions are listed.

**What changes (measurement only; the nightly build, the site and the feeds
are unchanged):**

- `measure_leagues.py` sets the unused `league_keyword` on the five college
  candidates: "SEC Women's Basketball Tournament", "Big Ten Women's
  Basketball Tournament", "ACC Women's Basketball Tournament", "Big 12
  Women's Basketball Championship" and "Big East Women's Basketball
  Tournament". None was read from a Ticketmaster attraction page; they are
  guesses for a run to confirm or rule out, and the strings the site later
  uses come from a run's results, not from these.
- A keyword-only candidate, `ncaaw-ncaa-tournament` ("NCAA Women's
  Basketball Championship"), searches no team (`search_teams=False`). Its
  events are only matched against the 34 tracked Big Ten and SEC schools, so
  "attributable to a listed team" counts the sessions that could reach a
  team page as a home game (the plan's W3 risk).
- Each keyword's result also counts events whose name says "tournament" or
  "championship", since a keyword search also returns teams' regular games.
  Still counts only: no name, id, URL, venue or price leaves the module.
- Requests: each keyword is one request per page, at most 5 pages. "all" now
  makes at least 100 (94 before). `ncaaw-ncaa-tournament` alone makes 1 to
  5. `ncaaw-big-ten,ncaaw-sec,ncaaw-ncaa-tournament` makes at least 39. The
  1,500 cap and the 5,000-a-day limit are unchanged.

**Enforced by** `tests/test_measure_leagues.py`: a session counted apart from
a team game the same keyword returns, a keyword-only candidate that makes one
request and still matches a session at a school's arena, a control that
switches team search back on and sees the team searched, a failed keyword
that leaves the counts empty instead of 0, and the registered keywords.

Revisit after the runs planned for about 2026-12-15 and 2027-01-12: pass if
each conference tournament has at least one dated session listing, and copy
the attraction names that match into the build's plan; otherwise build
nothing for tournaments this season.

## 0033 — The Connecticut Sun are now the Houston Comets, at a new address; the old feed and page keep working (2026-11-05)

**Why:** the WNBA and NBA boards approved the sale of the Connecticut Sun to
Tilman Fertitta and the team's move to Houston "beginning with the 2027
season" (WNBA release, May 13, 2026). The league's own team site,
comets.wnba.com, and the wnba.com Teams menu call the team the Houston
Comets. The page at /wnba/connecticut-sun/ was titled "Connecticut Sun
schedule", and its official ticket link, sun.wnba.com/tickets, now
redirects to a wnba.com page that still names Mohegan Sun Arena. This is the
first real use of the rename path in 0017.

The decision (`config.py`, option B of the 2026-11-05 research note; Chelsea
has not yet confirmed it, the old data file or the timing):

- The team is `Team(slug="houston-comets", name="Houston Comets",
  search_names=("Connecticut Sun",), former_slugs=("connecticut-sun",))`.
  The new page and feed are /wnba/houston-comets/ and
  /ics/wnba/houston-comets.ics. The feed at /ics/wnba/connecticut-sun.ics is
  the same bytes (same UIDs), so a subscriber's calendar keeps working with
  no duplicate games. The old page is the noindex notice that points to the
  new one, and the sitemap lists only the new page. "Connecticut Sun" stays
  searched and accepted in event names while any Ticketmaster listing uses
  it (one more request per build); drop it once none does, but never drop
  the former slug.
- No page record is written at the former slug. Records are never deployed
  (0024), so there was no published copy to keep.
- A new `Team.history_note` says "The Connecticut Sun moved to Houston and
  became the Houston Comets for the 2027 WNBA season." on the team page and
  on the notice page. While a fetched build lists no Comets game (the 0029
  empty-page case), both add "The 2027 schedule is not out yet." Nothing on
  either page implies a game is listed.
- The first build after the move finds no houston-comets.ics on the live
  site. `guard.fetch_previous_publish` then reads the team's former-slug
  feed as its previous publish, so the publish guard compares against it
  and the Sun's played 2026 games stay in both feeds (0027) instead of
  being dropped as if the team were new.
- Official ticket link: comets.wnba.com/tickets (HTTP 200, title "Tickets",
  fetched 2026-11-05; the site had no robots.txt, a 404). The team sells
  through AXS, not Ticketmaster, but no axs.com team page exists yet, so no
  seller row is added: the page keeps the usual Ticketmaster empty state.
- `make a11y` had never run on a real notice page. Its meta refresh made
  pa11y check the team page instead, so notice pages are left out of the
  URL list and checked without the refresh as
  `_a11y-fixtures/moved-<league>-<slug>.html`. That check found the page's
  full-URL link 360px wide at a 320px viewport (WCAG 1.4.10), so the link
  now wraps like the subscribe links do.
- Team shop: Fanatics' sitemap (robots.txt allows it), read again
  2026-11-05, has a Connecticut Sun store and no Comets store, so the shop
  entry is dropped. The team's own store (rocketsshop.com) is not Fanatics.

**Enforced by** `tests/test_team_identity.py`: the pinned slug list is 84
with `connecticut-sun` kept as a former slug, the two feeds are identical,
the old page is a noindex notice outside the sitemap, the Comets page names
the move and says the 2027 schedule is not out while nothing is listed, and
the first build after the move reads the Sun's feed and keeps its played
game (both fail without the guard change). `tests/test_build.py`'s
head-to-head fixture keeps the event name "Atlanta Dream vs Connecticut Sun"
under the Comets' slug, which proves the old name still matches.

Not checked: whether fans search "houston comets schedule" (Search Console
can show it once the 2027 schedule is out), and the Toyota Center as the
home arena, which comes from news reports of the team's press conference,
not the team site. Most Comets home games will probably never reach this
site, since Ticketmaster does not sell them.

Revisit when an axs.com page for the Comets appears (add an AXS seller row
like the Dallas Wings'), when no Ticketmaster listing uses "Connecticut
Sun" any more (drop the search name), or if Fanatics lists a Comets store.

## 0034 — Count the home games Ticketmaster misses against Wikipedia, publishing nothing from it (2026-11-05)

**Why:** eight teams list few or no home games because their tickets are
sold outside Ticketmaster's Discovery API (Minnesota Frost, Vancouver
Goldeneyes, and Minnesota, Purdue, Michigan State, Indiana, Arkansas and
Missouri; about 123 games on 2026-11-05). DECISIONS 0006 keeps Ticketmaster
the only source, and 0024 says to revisit that only when a second source
passes 0003. Wikipedia is the one permitted, machine-readable candidate
(CC BY-SA 4.0). Before anyone decides to use it, the size of the gap and
Wikipedia's accuracy need numbers.

**Owner decisions (2026-11-05):**

- 1a: build a counts-only measurement of Wikipedia against Ticketmaster.
  It publishes no Wikipedia event data anywhere: no feed, page, artifact
  or committed file carries a Wikipedia game. Counts only.
- 2a: if anything from a second source is ever published, it is labeled
  with its source and license and kept separate from Ticketmaster events,
  and only after a legal read of whether ShareAlike reaches a feed that
  also holds Ticketmaster content. Nothing is built for this now.
- 3a: the WNBA teams whose seller is not Ticketmaster (Dallas Wings, Las
  Vegas Aces, Los Angeles Sparks, Minnesota Lynx, Houston Comets) are
  re-measured after the 2027 schedule is released (expected December
  2026). They are not in this measurement's list yet, and are not counted
  as gaps without numbers.
- 4a (Missouri in the seller table) is a separate change to 0013.

**The decision:**

- `.github/workflows/measure-gap.yml` runs only on `workflow_dispatch`, with
  `contents: read`, no write token, no deploy, pinned actions and a
  20-minute timeout, like measure-leagues.yml (0022).
- `pipeline/src/wsc_pipeline/measure_gap.py` reads a fixed list of 14
  English Wikipedia article pages (`WIKI_SOURCES`: the 2026–27 PWHL season
  page for all 12 PWHL teams, and 13 college team-season pages): the nine
  vendor-gap teams (the eight above plus PWHL Las Vegas) and 16 teams
  Ticketmaster lists, as controls. It counts each team's upcoming home
  games there, and the home games the site's own search and attribution
  code (`build._search_team`, `build.attribute_games`,
  `site_data.tracked_team_is_home`) finds on Ticketmaster.
- Shared games are a Wikipedia home game and a Ticketmaster home game
  against the same opponent at most 7 days apart. One agrees when the
  dates are equal and, where Wikipedia names a venue, Ticketmaster's venue
  city or venue name is in Wikipedia's site cell. The PWHL season tables
  name no venue, so PWHL games are compared on date only; the report says
  how many games had a venue compared. **The bar is 95% agreement on
  shared games**, summed over every team both sources list.
- It writes counts only (per team: home games on each side, missing,
  shared, same date, venue compared, same venue, agree; and the totals) to
  the job summary and a `gap-measurement` artifact kept 30 days. No date,
  opponent, venue, time or event name from either source is written. A
  page that is missing, failed or has no schedule table the parser
  recognizes is "not measured", never 0; a failed fetch fails the run
  after the counts are written.
- The test fixtures copy only the shape of Wikipedia's tables; every date
  in them is invented.

**How Wikipedia is read.** One request per title (the PWHL page is read
once for 12 teams), at most one every 3 seconds, at most 40 a run, with
the User-Agent `NextHomeGame-gap-measure/0.1 (https://nexthomegame.com/;
chelsea@chelseakr.com) python-httpx`, as Wikimedia's User-Agent policy
asks. The brief asked for the REST API (`/api/rest_v1/`), but
en.wikipedia.org's robots.txt of 2026-11-05 has `Disallow: /api/` and
`Disallow: /w/` for every user agent (only `/api/rest_v1/?doc` is
allowed), and says "friendly, low-speed bots are welcome viewing article
pages". So the module reads article pages under `/wiki/` only, never `/w/`
or `/api/`, and a test fails if a request goes anywhere else. Switching to
the REST API is a one-line change to `WIKI_BASE` if the owner decides
robots.txt does not bind an API client.

**Ticketmaster load:** about 30 Discovery requests a run (25 teams, a few
with a second search name), capped at 300, inside the 5,000 a day the
nightly build shares.

**Enforced by** `tests/test_measure_gap.py` (no network): the PWHL parser
skips preseason, standings and other sections and gets the year right;
the college parser keeps only rows with no "at" or "vs." in front; a
missing, failed, capped or table-less page is never a count; pairing uses
each Ticketmaster game once; and the written report holds none of the
fixtures' dates, opponents or venues.

**Revisit** after about two weeks of runs (from about 2026-11-19), and
again after the 2027 WNBA schedule is out. If agreement is at least 95%,
publishing Wikipedia-sourced home games for the gap teams can be proposed,
subject to 2a. If it is below, or fewer than half the gap teams' pages
parse, build nothing more from Wikipedia.

## 0035 — The "Floodlight" identity: scoreboard black, one lime highlight, a ticket for a mark (2026-11-05)

**Why:** the site's navy and gold were a stock sports look, and the
portfolio's other sites (Tide Hours, Lake Notice) use navy and teal on a
blue night, so in dark mode they read as one template. The brand mark was
a navy calendar drawn on a navy header, so only its gold dot showed. Chelsea
asked on 2026-11-05 for each monetized site to look as finished and as
distinct as Family Greenhouse.

The decision:

- Two brand constants, the same in both color schemes: scoreboard black
  `#16131d` (header, footer, hero, table heads, subscribe buttons) and
  floodlight lime `#d4f24a`. Lime keeps the one meaning gold had (0013's
  "this is a real next game"): the hero's date chip and ticket button and
  a non-zero league game count. Focus rings and button hovers borrow it.
  It is never text and never a link color.
- Paper stays white. Dark mode is a warm black (`#0f0d14`), not blue.
  Links are ink in light mode and near-white in dark mode, always
  underlined; visited links are berry `#7b2d6b` on paper and pink
  `#f2a7d8` on dark. Every pair is computed from the CSS tokens by
  `tests/test_design_identity.py` and clears 4.5:1 for text and 3:1 for
  outlines in both schemes.
- The mark is a lime admission ticket (two notches, a tear line, a dot on
  the stub) on a black plate. On the black header the plate disappears and
  the ticket carries the mark. It draws no league's or team's mark, and the
  league art in the social cards stays generic balls and a puck.
- The motif is the ticket: the next-game hero has a dashed tear line with
  two notches, the subscribe box has ticket-stock edges and two lime
  binder tabs, and a lime-then-ink "lane stripe" sits under each H1 and
  along the top of the header and footer.
- Type is unchanged: Big Shoulders Display and Text over Public Sans, all
  self-hosted. The wordmark is set in Big Shoulders Display capitals.
  Both Big Shoulders faces are preloaded and use `font-display: optional`,
  not `swap`: without Arial Narrow (CI's Linux runner, most Android phones)
  the fallback is far wider, the header wrapped to two lines and then
  snapped back to one when the webfont arrived, moving the whole page (CLS
  0.261 on every Lighthouse page in CI, budget 0.1). With `optional` the
  page keeps whichever face it painted with. Public Sans stays `swap`.
- Every page's header gets two plain links, "Leagues" (`/#leagues`) and
  "This week" (`/schedule/`). The home page lists the leagues before the
  all-games feed. No URL, `<title>`, H1 or meta description changes.
- Subscribe stays the team page's first action; the block order (0025's
  `TEAM_PAGE_NEXT_GAME_FIRST`, off) is unchanged.

**Enforced by** `tests/test_design_identity.py` (contrast of every token
pair in both schemes, with a control that a washed-out muted fails; lime is
never a `color:`; the brand constants do not change in dark mode; the
favicon is self-contained; every built page has the same header and the
home page's league anchor and order) and the existing `make a11y` and
`make perf` gates. `tests/test_internal_links.py`'s week-ahead control now
also removes the header links, because they are a second link to
`/schedule/`.

Revisit if Search Console click-through drops on pages whose OG image
changed, or if another portfolio site takes black and lime.

## 0036 — A calendar help page at /help/, built only from each app's own help pages (2026-11-06)

**Why:** the design audit for 0035 found one product surface Family
Greenhouse has and this site lacked: help. Team pages carry one line of
by-hand steps per app, but nothing says how to unsubscribe, how long a
change takes to reach a calendar, or why a team shows few or no games.
Chelsea approved building the page on 2026-11-05 (design audit decision
B(a)).

The decision:

- One new page, `/help/`, with its own title ("Calendar help: subscribe
  and unsubscribe | Next Home Game"), H1 ("Calendar help") and meta
  description. It is in the sitemap, dated by `site.HELP_UPDATED` like the
  privacy, accessibility and terms pages, and in `llms.txt`.
- Every page's header gets a third link, "Help", and the footer's policy
  line starts with "Calendar help". Each "Other calendar apps" box links it.
- The subscribe and unsubscribe steps, and every refresh figure, come from
  the app maker's own help page, read on 2026-11-06 and linked from the
  page (`site.HELP_SOURCES`): Apple (support.apple.com 102301, 102444 and
  the Mac Calendar guide's refresh and delete topics), Google (Calendar
  help 37100 and 37188) and Microsoft (the Outlook.com and Outlook on the
  web subscribe and add-a-calendar pages). Each site's robots.txt allowed
  those paths; requests named the project in their User-Agent.
- Refresh: the page says what the site does (rebuilt nightly at 08:13 UTC;
  each feed asks for a daily refresh, `ics.REFRESH_INTERVAL`) and only what
  each app documents: Mac Calendar's Auto-refresh setting; Outlook.com
  about every 3 hours and Outlook on the web about every 6, either of which
  can take more than 24 hours. Apple (iPhone and iPad) and Google publish no
  interval, so the page says it varies. No figure is guessed.
- Missing games: the page says plainly that the site reads only
  Ticketmaster's public listings (0006), that teams selling through AXS,
  SeatGeek or Paciolan may show few or no home games (0013, 0034), and that
  Missouri women's basketball sells through a Ticketmaster Account Manager
  store whose games are not in those listings. It also covers games not
  yet listed, games with no date (on the page, not in the feed) and
  canceled or postponed games (kept, with their status).
- The page links no ticket seller, so it carries no paid link; the footer
  keeps the site's affiliate disclosure (0018).

**Enforced by** `tests/test_help_page.py`: the refresh sentence is tied to
`ics.REFRESH_INTERVAL` and the cron in `pages.yml`; the named sellers must be
in `sellers.PRIMARY_SELLERS` and Missouri's seller must be the Account
Manager store; the example feed addresses must be files the build writes;
every page links `/help/` from its header and footer (with a control that
removing both leaves none); and the sitemap and `make a11y`'s coverage
check (`scripts/check_a11y_coverage.py`) must include the page.

Revisit when Apple, Google or Microsoft change these help pages (the
`HELP_UPDATED` date marks the last read), or when a second schedule source
is adopted under 0034.

## 0037 — Titles and descriptions follow the searched shape and claim only what the page has (2026-11-06)

*Amended 2026-11-19 by 0046: an empty WNBA page waiting for a season is now
"<team> schedule 2027: in your calendar once listed" when the name fits, and
the 28-day read of empty WNBA titles below ended early.*

**Why:** Search Console, the 28 days to 2026-11-06 (data starts 10-21;
sc-domain:nexthomegame.com): 779 impressions and 8 clicks over 72 pages, 189
of those impressions with a query Google reports. Almost every named query
is "<team> schedule", "<team> schedule <season>", "<team> home games" or
"next <team> game". The site's top query, "phoenix mercury schedule 2027"
(18 impressions, position 8), outnumbered "phoenix mercury 2027 schedule"
(7), but the empty WNBA pages were titled "<team> 2027 schedule", unlike the
"<team> schedule 2026-27" of every page with games. Empty pages of teams
that sell elsewhere (Aces, Wings, Lynx, Sparks) were titled just "<team>
schedule". Many descriptions were 94 to 116 characters, because the
opponent kept Ticketmaster's "Womans Basketball" or "Women's Basketball"
suffix and pushed the fuller forms over the limit. And an away-only page of a
team that sells on Ticketmaster said "every home and away game".

The decision (`site.py`, templates only, no per-page text):

- An empty WNBA page waiting for a season is "<team> schedule 2027: add it
  to your calendar", and its description starts "<team> schedule 2027.
  Ticketmaster has not listed the 2027 games yet". DECISIONS 0029's rules
  for when a year is shown are unchanged.
- Any other page with no game listed is "<team> schedule: calendar and
  official ticket page" when the page shows a verified official ticket link
  (the same lookup as the "Get tickets" section), else "<team> schedule: add
  it to your calendar", else "<team> schedule". It never says "tickets",
  "ticket links" or "home games".
- A page with games but no home game never says "every home and away game",
  whoever the seller is: "listed games with dates, venues and ticket links.
  No home game is listed yet".
- The opponent drops every spelling of the "women's basketball" suffix.
- Descriptions aim for 120 to 155 characters: each template gained
  middle-length forms so a long name falls to a full sentence, not a stub.
  The 155 cap stays in `validate_seo`; the 120 floor is a test, not a build
  failure, so a future long name cannot block the nightly deploy.

**Enforced by** `tests/test_search_console_titles.py` (every configured team
in seven scenarios: length, and no home-game, tickets, season or official
link claim the page does not back; four controls that each assert their
sabotage applied). The Thorns goldens in `tests/golden/team_order_*.html`
were re-rendered for the empty-page title and the unfetched description
only.

Revisit after 28 days of Search Console data on the new titles: if
click-through on empty WNBA pages does not move, or if a query shape not
listed here starts to dominate.

## 0038 — Search snippets answer "next home game" truthfully; women's basketball titles stay as they are until #94 can be judged (2026-11-08)

**Why:** Search Console, 2026-10-11 to 11-07 (data starts 10-21): 882
impressions, 10 clicks, 233 of the impressions with a query Google reports.
The queries that rank near the top ask when the next game is: "next home
game" (8 impressions, position 3.9), "next valkyries home game" (position
8.5), "when is the next valkyries game" (11.5). Reading the live pages also
showed four template faults: "Golden State Valkyries" was one character over
and lost its calendar words; "Women Basketball" escaped the opponent suffix
rule, which dropped Illinois to a short description; South Carolina's name was
too long for any form with the league in it and lost "schedule"; and "PWHL
Detroit (PWHL)" said its league twice.

The decision (`site.py`, templates only, no per-page text):

- An empty WNBA page's description answers the "next game" query with the
  truth: "Ticketmaster has not listed the 2027 schedule yet, so no next home
  game is listed". Its title still never says "home game" (0037).
- The home page's description says "Find your <leagues> team's next listed
  home game". "listed" stays, because some teams sell where the site cannot
  see.
- An empty WNBA title gains "add to your calendar" as a shorter form. A name
  containing its league skips the parenthetical. A description too long for
  the parenthetical still leads with "<team> schedule <season>". The opponent
  suffix rule also takes "Women Basketball".

**Held, by Chelsea's call (2026-11-08):** women's basketball titles do not
change. A proposed form, "<school> women's basketball schedule <season>: next
home game", would have taken "tickets" from 27 titles and the season from 9 on
the 2026-11-08 listings. #94's titles have only just gone live and have no data
of their own, so a second title change now would leave neither measurable. On
2026-12-07, judge #94's titles, then decide the held titles.

Not changed: 0029's year rules, 0030 (no event data is involved) and the
away-only seller wording from #95. The "Women Basketball" fix changes
descriptions only: a title never names the opponent.

**Enforced by** `tests/test_search_console_titles.py`, which also pins the held
titles.

## 0040 — League pages lead with the next listed game; college teams are linked by the name a fan searches (2026-11-09)

**Why:** Search Console, 2026-10-12 to 11-08: 975 impressions, 10 clicks.
In-season pages carry most of the ranked impressions: the Big Ten team pages
sit at positions 6 to 10 (USC 45 impressions, Michigan 43, Iowa 38), and the
PWHL pages draw "<team> schedule 2026-27" and "pwhl schedule" queries. Team
pages already open with the next home game (0025, 0038); league pages opened
with a sentence about the page, and their descriptions named no game. The
college rosters, the "more teams" lists and the no-home-game note showed the
Ticketmaster keyword ("Purdue Boilermakers Womens Basketball"), while fans
search "<school> women's basketball" and the page's own heading says that.

The data were checked the same day: all 46 PWHL and women's basketball feeds
hold 2026-27 games only, with no duplicate dates, no other sport and no
cancelled listing. The PWHL's own schedule (thepwhl.com, read once,
robots.txt allows it) opens the regular season on 2026-12-05, and the
opening games on the site match it in date, time and venue. The known gaps
stay as 0006 and the 2026-11-07 readiness check left them: the Minnesota
Frost (SeatGeek) and Vancouver Goldeneyes (Ticket Leader) sell their home
games outside Ticketmaster, and their pages say so.

The decision (`site.py`, templates only):

- A league page's first sentence is the next game Ticketmaster lists, with
  both teams, the venue, the date and the venue's local time ("start time
  not announced yet" when Ticketmaster has none). It says "Ticketmaster
  lists" because a game sold elsewhere can come first. Its description leads
  with "Next game: <date>, <home> vs <away>" when that form is 120 to 155
  characters. Nothing is said when no dated game with both teams is listed,
  or when the build did not check.
- College schools in that sentence are named as the team pages' descriptions
  name opponents (`_opponent_label`): "Vanderbilt vs Morehead State Eagles".
- The league roster, the "more teams" list and the no-home-game note name a
  college team by `Team.title_name` ("Purdue women's basketball"). Pro teams
  are unchanged. Feeds, data files, breadcrumbs and structured data keep the
  shown name.

Not changed: every page title (0038 holds the women's basketball titles until
2026-12-07, and "tickets" stays in them), team page descriptions, and the
pipeline's sources.

**Enforced by** `tests/test_league_next_game.py`, with three controls.

## 0041 — The four PWHL expansion teams take the names the league gave them, at the same addresses (2026-11-14)

**Why:** on 2026-11-10 the PWHL named its four expansion teams the Detroit
Clutch, the Hamilton Havoc, the San Jose Sea Lions and the Vegas Vanguards
(each team's page on thepwhl.com, robots.txt allows it, read 2026-11-14;
`/en/teams/detroit-clutch` and so on). Ticketmaster renamed most of their
listings the next day, in English and, for the Victoire's home games, in
French ("Havoc de Hamilton", "Sea Lions de San José", "Vanguards de Vegas").
The site still searched for "PWHL Detroit" and the other working names, so
from the 2026-11-12 build every game listed under a new name left the team's
own page and feed. That night's publish guard listed 18 Detroit, 16 San
Jose, 4 Hamilton and 3 Las Vegas games as vanished, and the next night's
more; the guard did not refuse either build, because each team kept at least
one game under its old name (its team rule fires only when all of a team's
games vanish). On the 2026-11-14 live build the Detroit page listed 2 games
and San Jose's 4, all away, both saying no home game was listed, while the
PWHL calendar carried 14 "Detroit Clutch" and 14 "San Jose Sea Lions" games
found by the opponents' searches. Games between two renamed teams were in no
calendar at all. Hamilton's 2026-12-05 opener at Montréal ("La Victoire De
Montréal vs Havoc de Hamilton") was missing from Hamilton's page and feed.

The decision (`config.py`, the 0017 rename path with a new address, as the
Comets moved in 0033; Chelsea chose new addresses on 2026-11-14):

- Each team moves to a slug of its new name, the same path thepwhl.com uses:
  `detroit-clutch`, `hamilton-havoc`, `san-jose-sea-lions`,
  `vegas-vanguards`. Its old slug (`pwhl-detroit` and so on) becomes a
  `former_slugs` entry. The build writes the same feed, byte for byte and
  with the same UIDs, at the old path too, so a calendar subscribed to
  `/ics/pwhl/pwhl-detroit.ics` keeps getting every game and nobody
  subscribed to both sees one twice. The old page is the noindex notice
  ("Detroit Clutch has a new page address", the note below, and "A calendar
  you already subscribed to keeps working at its old address.") with a meta
  refresh to the new page. The sitemap lists only the new page. On the
  first build after the move the live site has no `detroit-clutch.ics`, so
  the publish guard and the played-games history read the old feed as the
  previous publish (0033's `guard.fetch_previous_publish` change), and the
  team is not treated as new. Old feeds are never dead: a former slug is
  kept for as long as anyone might subscribe to it.
- `name` becomes the new name (the Ticketmaster keyword and the name every
  page, title, calendar name and link shows), and `search_names` keeps the
  working name ("PWHL Detroit"), searched and recognized while any listing
  uses it, plus the French name where Ticketmaster has used one. That is 7
  more Discovery requests a night. No Detroit French name has been seen, so
  none is searched.
- Search: the old pages had a few impressions for "pwhl detroit" and "pwhl
  san jose" queries. GitHub Pages cannot send a 301, so the notice's meta
  refresh is the only pointer; Google usually follows an instant refresh
  like a redirect, but that is not guaranteed. The notice and the team page
  both still name "PWHL Detroit" in the note. Check Search Console after the
  2026-12-05 opener for the new and old addresses.
- Each team page says, in `Team.history_note`, "PWHL Detroit is now the
  Detroit Clutch. The league announced the name on November 10, 2026." (and
  the same for the other three), so a fan who searched the old name sees why
  the page changed.
- The PWHL roster is in alphabetical order of the new names, so the Vegas
  Vanguards move to the end.
- The four official ticket links (0019) move to the addresses the old ones
  now redirect to, each fetched 2026-11-14 with HTTP 200, no redirect and a
  ticket page title ("Tickets | Detroit Clutch | PWHL - ..."), under the
  light-read allowance recorded at 0006. The Vegas AXS seller row moves to
  the new slug unchanged; its AXS page was not re-checked. `measure_gap.py`'s
  rows move to the new slugs.
- The home page's list of every team names a college team as its own pages
  title it ("Iowa women's basketball"), as the league rosters and "more
  teams" lists have since 0040. Pro teams are unchanged except for the four
  new names.

Not changed: any UID or existing feed path (each old path is still
published); every other team; the publish guard's rules; `measure_gap.py`'s
Wikipedia city names. The guard gap above is not fixed here: a rename that
leaves one game under the old name looks like ordinary churn to it. Chelsea
asked on 2026-11-14 for the build to flag it, as a separate change.

**Enforced by** `tests/test_pwhl_expansion_names.py` (every name shape seen on
2026-11-14 recognized, other teams of the same cities not, the home flag,
the searched names, a negative control with the old registry that keeps only
the old-name game, the page's note and title, the ticket links, each old
feed byte-identical to the new one, each old page a noindex notice outside
the sitemap, and the first build after the move reading the old feed),
`tests/test_team_identity.py` (88 pinned slugs, the four old ones as former
slugs) and
`tests/test_internal_links.py` (home page names, with a control).
`tests/test_search_console_titles.py`'s "a name that says its league" check
now renders the renamed teams under their former names, since no configured
team is named "PWHL <city>" any more. The Boston Fleet golden page was
re-rendered for its "more teams" list only (new names and addresses).

## 0042 — The publish guard flags a team that loses more than half its upcoming games (2026-11-14)

**Why:** on 2026-11-10 the PWHL named its expansion teams, and Ticketmaster
renamed most of their listings the next day. The site still searched the old
names, so the 2026-11-12 build lost 18 of PWHL Detroit's upcoming games and
16 of PWHL San Jose's (nightly run 43182099078), and the next night more.
Each team kept a game or two still listed under its old name, so the guard's
team rule (all of a team's games, ADR 0006) never fired, and the loss sat in
COVERAGE.txt for three nights without anyone seeing it. The fix for the names
is DECISIONS 0041; this one is about noticing the next time.

**Decision (owner, 2026-11-14: "Yes, flag it"):** flag, do not refuse.

- A team that had at least `min_previous_upcoming` (3) upcoming games and lost
  more than `flag_team_vanished_share` (0.5) of them, but not all, is
  flagged. The build still publishes. The guard writes a `FLAGGED:` line,
  naming the team, the count, the share and the vanished games, to the run
  log, as a `::warning` annotation under GitHub Actions, and in COVERAGE.txt,
  which `pages.yml` copies into the job summary. The line suggests checking
  for a renamed team or a keyword that stopped matching.
- Why not refuse: ADR 0006's refusals stop every league's nightly update, not
  one team's, and its rules are "deliberately slow to fire". A short list can
  lose most of its games for ordinary reasons (a playoff series that ends
  early drops its "if necessary" games). A team that loses everything is
  still refused, as before.
- Exactly half is not flagged; the share must be over it, like the league
  rule. A team whose fetch was cut short is not flagged (its missing games
  are not known to be gone), and a team below the minimum is not flagged.

What a flag does not do: nobody is emailed. A successful run with a warning
annotation is visible on the Actions run page and in its summary only. If
that is not enough, the next step is an issue opened by the workflow, like
the freshness alarm's (ADR 0003), which needs `issues: write` on the pages
workflow.

**Enforced by** `tests/test_publish_guard.py`: the 2026-11-12 shape (18 of
20 gone) is flagged and published; the annotation; the threshold at 10, 11
and 19 of 20; below the minimum; all gone is refused and not flagged; a
truncated fetch is not flagged; a control with the share at 1.0; and an end
to end pair of builds whose COVERAGE.txt carries the flag. Disabling the
rule fails 6 of these.


## 0043 — An /about/ page that says who makes the site and how it earns, from what the site already says (2026-11-17)

**Why:** Ticketmaster's affiliate program (via Impact) has turned the site
down twice: Ticketmaster in September 2026, Impact's general Marketplace
application on 2026-10-20. Neither gave a reason. Impact's own help pages
name "limited traffic or audience" and media properties that "can't be
verified" as common reasons. The site had a privacy page, terms, help and
an accessibility statement, but no page that says plainly what it is, who
makes it and how it earns. Chelsea decided on 2026-11-16 to add one and then
reapply to Ticketmaster once, with no other ticket seller (0024 stands), and
to stop money work if there is no approval by 2027-03-31. The page's text
waits on her approval in the pull request.

The decision:

- One new page, `/about/`, with its own title ("About | Next Home Game"),
  H1 ("About Next Home Game") and description. It is in the sitemap, dated
  by `site.ABOUT_UPDATED` like the other site pages, in `llms.txt`, and in
  `make a11y`'s coverage list. The footer's page line starts with "About".
  The header keeps its three links.
- Nothing on the page is new information. Each part comes from the code or
  from a page that already says it:
  - what it covers: the league list and team counts from `config.LEAGUES`;
  - where the games come from: the footer's own Ticketmaster Discovery API
    and Terms of Use links and its "no league's own schedule" and "no
    ticket prices" sentences, plus the terms page's "can be wrong or late";
  - independence: `feeds.INDEPENDENCE_LINE` (0024);
  - who makes it: "one person", named as `/terms/` already names her
    (`site.OPERATOR_NAME`, which both pages now read);
  - how it earns: the terms page's affiliate paragraph, on the same switch
    (`_any_paid`), so it says "commission" exactly when a link can earn
    one (0018);
  - analytics: one sentence when the build has a GA4 ID (0012), and a link
    to `/privacy/` in both states;
  - contact: the email address the footer, `/terms/` and `/help/` already
    publish.
- What the page never says: that the site is untracked, or anything that
  reads as a promise of no measurement (GA4 runs on the pages); and no
  postal address. The site publishes an email address and nothing more.

**Enforced by** `tests/test_about_page.py`: the league list equals
`config.LEAGUES`; the source links equal the footer's; the name equals the
terms page's; the earning paragraph follows the paid-link switch both ways;
the analytics sentence appears only with an ID; no "untracked" phrasing in
any of the four states (with a control); no street address or postcode
(with a control); every page's footer links `/about/` (with a control that
removing the link leaves none); and the sitemap, `llms.txt` and the
accessibility coverage check include the page.
`tests/test_removal_contact.py` now counts `/about/` among the pages that
name the address in their own text.

Revisit when the site starts earning (the earning paragraph switches on its
own, but the page's date must move), when a second data source passes 0003,
or when the maker or the contact address changes.

## 0044 — A ticket link is an https address on a listed host, or the game is listed without one (2026-11-17)

**Why:** the security review of 2026-11-17 (outside this repo). A game's
ticket link is the `url` Ticketmaster's Discovery API sends, and the site
shows it on the pages, in the structured data and in every calendar feed.
The only check was that it began `http://` or `https://`. Discovery lists
events from more than one platform, so the site was vouching for any web
address a listing carried. Nothing here reports that one ever did: on
2026-11-17 the six live league feeds held 619 events, every link https, 569
on `www.ticketmaster.com` and 50 on `www.ticketmaster.ca`.

**Decision:**

- **The list** (`pipeline/src/wsc_pipeline/ticket_hosts.py`): any
  subdomain of `ticketmaster.com`, `ticketmaster.ca` and `livenation.com`
  (Ticketmaster's own sites), and of `gofevo.com` (`sellers.py` already
  labels it: a few Discovery events' own link is a team's group offer
  there); and exactly the hosts this repository already records as a
  team's or league's official seller or ticket page (0013, 0019:
  `sellers.PRIMARY_SELLERS`, `official_tickets`; 99 hosts today, such as
  `axs.com`, `seatgeek.com`, `gophersports.evenue.net`, `storm.wnba.com`).
  A recorded host is exact: `gophersports.evenue.net` is listed,
  `evenue.net` is not. Adding a seller with its evidence, as 0013 asks,
  adds its host.
- **The rule:** https, the default port, no user name or password, an
  ordinary host name, printable ASCII with no backslash. Plain `http` is
  left out, on Ticketmaster's hosts too. An address is never rewritten to
  https or to another host: that would be a guess.
- **Anything else is left out, and the game stays.** The game is on its
  pages and in its feeds as before, with no "Buy tickets" link, no `URL`
  and no "Buy:" line, and no `offers` in its structured data. That is how
  a game with no link from Ticketmaster already reads.
- **A tracking link is judged by where it goes** (0018). Its plain
  destination must be on the list, and the link itself must be on one of
  Impact's shared domains (`impact.IMPACT_SHARED_DOMAINS`) or on a listed
  host. A tracking-link path on any other host is still recognised, so it
  can never reach a feed, but the link is now left out instead of being
  shown under its destination's name. A tracking link with no destination
  to read is left out.
- **The feeds, including the played games they keep** (0027). A kept game
  is a copy of what an earlier build published, so `history.kept_played`
  takes an unlisted link out of the copy (its `URL` and its "Buy:" line)
  and changes nothing else. `validate_ics` (check 14) refuses a build in
  which any event's `URL` or "Buy:" address is not an https address on a
  listed host, before deploy.
- **Checked where the link is used as well as where it is read:**
  `normalize.feed_ticket_url` and `sellers.buy_link` apply the list again,
  so a game built without `normalize_event` is held to it too.
- **Counted, not named.** The coverage report says per league how many
  games are listed without the link Ticketmaster sent. It gives a count and
  never the address. If Ticketmaster starts using another site of its own,
  the count shows it, and the fix is one line in `ticket_hosts.py`.
- **Not changed:** which seller a game links to (0013); the affiliate
  rules (0018); `sellers.seller_label_for_url`, whose labels still cannot
  be a recorded seller's name, so an event link can never take a seller's
  affiliate template; the Discovery query.

**Enforced by** `tests/test_ticket_hosts.py`: listed links are kept as they
are; 28 others are left out (another host, `http`, a look-alike domain, a
port, a user name, a backslash, a tab, a recorded seller's other
subdomain), each first shown to differ from the listed one; every seller
page and official ticket page this repository records, and the two hosts in
the live feeds, pass; a game with a link elsewhere is on the page, in the
record and in the feed without it; a game built another way cannot carry
one; a kept played game loses an unlisted link and keeps a listed one,
through two real builds; and the deploy gate refuses a feed changed to
carry one. `tests/test_affiliate_feed_guard.py` and
`tests/test_security_hardening.py` are updated for the two behaviours that
changed (`http`, and a tracking link on a host that is not Impact's).

Revisit when Ticketmaster's event links move to a host not listed (the
coverage count), or when a second data source passes 0003.


## 0045 — The publish guard retries a previous-feed read before counting it unreadable (2026-11-18)

**Why:** the nightly publish of 2026-11-18 was refused because one request,
re-reading the previous Minnesota Golden Gophers Big Ten feed from the live
site, got HTTP 503 (`docs/incidents/2026-11-18-stale-listings-503.md`, #105).
The guard was right to refuse a feed it could not read (ADR 0006: since 0027
the live feeds are the only copy of the played games they keep), but nothing
tried the request again, so one transient error froze every league for about
13 hours until the run was re-run by hand. This is the postmortem's first
action item.

**Decision:** retry before refusing; the refusal itself is unchanged.

- A previous-feed read (team feeds, former-slug feeds and league feeds,
  `guard._FeedReader`) that times out, cannot connect, is cut off by the
  server, or gets HTTP 429 or any 5xx is tried again: three attempts in all,
  waiting 2 s before the second and 4 s before the third.
- A 404 is a new feed and is never retried; nor is any other status (a 403
  or 410 is an answer, not a blip), a 200 whose body is not a feed, or any
  other request error (a redirect loop, say).
- One build retries at most six times across all feeds (`_RETRY_BUDGET`),
  so a site that is down for good adds at most 18 s of waiting and six
  requests before the build refuses as it did. After that every feed gets a
  single attempt, and the run log says so once.
- Each retry is a line on stderr, so the run log shows the URL, what failed
  and which attempt is next. Once retrying stops, the feed is recorded as
  unreadable with the same reason as before (`HTTP 503`,
  `request failed (ReadTimeout)`), and the guard refuses its league exactly
  as before. Five consecutive transport failures still stop the reads; a feed
  counts once, after its retries.
- `Retry-After` is not read: GitHub Pages does not rate limit these reads in
  practice, and a fixed backoff keeps the added time bounded.

**Not changed:** what counts as a vanished game, the thresholds, the
overrides, what a refusal does, or the Ticketmaster client's own retries.

**Enforced by** `tests/test_guard_retry.py`: a 503 then a 200 reads the feed
and publishes, after one 2 s wait; a feed that answers 503 every time is
tried three times, waits 2 s and 4 s, and still refuses its league with
`HTTP 503`; a 404 is one request and a new team; 400, 401, 403, 410 and 418
are one request each and refuse; 429, 500, 502, 504, read and connect
timeouts, connection and read errors and a dropped connection are each
retried; a redirect loop is not; a league feed is retried too; and a site
that answers 503 everywhere spends exactly six retries, 18 s in all, says
so once, and refuses every league. `tests/test_publish_guard.py`'s
give-up test now allows the six retries. Setting `_ATTEMPTS` to 1 fails 14
of these.

Revisit if a refusal for an unreadable feed happens again after its retries,
or if the live site starts sending 429 with a `Retry-After` longer than 4 s.

## 0046 — An empty WNBA page says its games arrive in your calendar once listed; the 0037 read ends early (2026-11-19)

**Amends** 0037, which titled an empty WNBA page waiting for a season
"<team> schedule 2027: add it to your calendar" and planned to judge that
title after 28 days of Search Console data (about 2026-12-04).

**Why:** Search Console, 2026-10-22 to 11-19 (sc-domain:nexthomegame.com).
`/wnba/houston-comets/` had no impressions until 11-09 and 24 to 33 a day
from 11-15. "houston comets schedule 2027" had 61 impressions at position
7.2 with 1 click, "houston comets 2027 schedule" 40 at 6.0 with none, and
Phoenix Mercury's two "2027" queries 49 at 8.4 with 1. That is 2 clicks
from 150 impressions (1.3%) at about position 7, where Lake Notice gets
4.8%. Houston and Phoenix are the only pages the 0037 read had data for,
so they already answer it. "add it to your calendar" says what to do, not
what the fan gets for it. The page itself was read live the same day: it
says Ticketmaster lists no game yet, with the four calendar buttons right
below, so the body is not the problem.

**Decision (Chelsea, 2026-11-19):**

- An empty WNBA page waiting for a season (`_awaited_season`) is titled
  "<team> schedule 2027: in your calendar once listed". The claim is true
  for every such page: only a team whose main seller is Ticketmaster waits
  for a season, and the body already says each game appears in the
  calendar once it is listed.
- It is the first form in `_team_title`'s waiting branch; the earlier forms
  stay behind it. A name of 16 characters or fewer fits the 60-character
  title limit. Nine pages change on today's teams (Atlanta Dream, Chicago
  Sky, Houston Comets, Indiana Fever, New York Liberty at exactly 60,
  Phoenix Mercury, Portland Fire, Seattle Storm, Toronto Tempo). Washington
  Mystics keeps "add it to your calendar" and Golden State Valkyries "add to
  your calendar".
- The description does not change.
- The 0037 read of empty WNBA titles ends now. The 2026-12-07 read of the
  women's basketball titles (0038) is on other pages and is untouched.

**Not changed:** the other branch of `_team_title`. Empty pages of the other
leagues, empty WNBA pages of teams that sell elsewhere (Aces, Lynx, Sparks,
Wings) and unfetched builds keep "<team> schedule: calendar and official
ticket page" or "<team> schedule: add it to your calendar"; they name no
season and promise nothing about listings. 0029's year rules, every page
with games, league pages and all descriptions are unchanged.

**Enforced by** `tests/test_search_console_titles.py`: the exact Houston and
Phoenix titles and the unchanged Houston description; every WNBA team's
empty title within 60 characters, in the new form when it fits and an
earlier form when it does not (Liberty at exactly 60, Mystics and
Valkyries over); Houston's titles with games unchanged; no page outside the
waiting branch says "once listed", in any of the seven scenarios; and a
control that lowers the limit by one and moves Liberty back to the old
form. `tests/test_empty_team_titles.py` and `tests/test_noindex_unlisted.py`
take the new form.

Revisit after 28 days of Search Console data on the new title (about
2026-12-17): if the Houston and Phoenix "schedule 2027" queries have 300 or
more impressions and a click-through rate below 1.3%, go back to "add it to
your calendar". Also revisit when the 2027 WNBA schedule is listed; the
pages then take the title with games on their own.

## 0049 — /contact/ and /support/ send visitors to /about/ (2026-11-29)

Numbers 0047 and 0048 are held by changes still in review.

**Why:** both addresses returned the 404 page. They are what people and
review tools try first for a way to reach a site, and /about/ (0043) already
has that: the removal address and what to write about.

**Decision (Chelsea, 2026-11-29):** each address is a notice page made by
`site.render_redirect` from `site.REDIRECT_PAGES`, the same shape as the
notice at a team's former slug (0033): a heading, a plain link to /about/, a
meta refresh to it with no delay, and noindex. GitHub Pages cannot send a
real redirect. Like every noindex page here it carries no canonical link
(`site._base`), and it is not in the sitemap, so neither address is a second
listing of /about/.

**Enforced by** `tests/test_redirect_pages.py`: both pages are built, are
noindex, refresh to /about/ and link it; the sitemap and llms.txt name
neither; `validate_seo` accepts the site, and refuses it when a redirect
page loses its noindex or the sitemap lists one. `make a11y` checks each
page without its refresh, as `_a11y-fixtures/redirect-<name>.html`, and
`scripts/check_a11y_coverage.py` requires both fixtures.

Revisit if /about/ stops saying how to reach the site, or if a real contact
or support page is wanted.

## 0051 — Seventh tracked league: Big 12 women's basketball (2026-12-19)

Number 0050 is held by a change still in review (#115).

**Why now.** 0023 held the Big 12 until the SEC pages had been live three
weeks and Search Console showed them indexed and shown. Checked 2026-12-19
(read-only, the site's Search Console property):

- URL Inspection: all 17 SEC pages (the league page and 16 team pages) are
  "Submitted and indexed", verdict PASS. None is a soft 404 or "crawled,
  not indexed".
- Search analytics, 2026-11-20 to 2026-12-17, all countries: the SEC pages
  had 995 impressions on 14 pages at an average position of 22.6, against
  549 impressions at 26.1 for the Big Ten's. US rows only: 359 impressions
  at 38.8 for the SEC, 166 at 48.3 for the Big Ten. 0023's comparison point,
  the Big Ten's 10.1 in October, no longer holds for either conference.

The season runs to the March tournaments, so a conference added now has
about three months of games to be found for.

**What ships,** the SEC pattern (0023) with the Big 12's 16 members for
2026-27 (big12sports.com's women's basketball standings, read 2026-12-19):

- `config.LEAGUES` gains `ncaaw-big-12` ("Big 12 women's basketball", short
  name "Big 12"), each team built by `_college_team` with the shared
  direction exclusions.
- **Kansas also excludes Arkansas** (`config.KANSAS_IS_NOT`): "Kansas
  women's basketball" is a phrase inside "Arkansas women's basketball", an
  SEC school's. measure_leagues.py already carried this exclusion for its
  candidate; it now reads the same constant.
- **Keywords, measured on the Discovery API** (the 0022 workflow, counts
  only). The candidate roster with seven probe names (run 50507615891,
  dispatched on main) counted 124 upcoming attributed events, all 16 teams
  with at least one, 12 with home games. The plain keywords alone (run
  50509418676, on this branch) found nothing for "Texas Tech Lady Raiders
  Womens Basketball" and one Iowa State game fewer. So Texas Tech is "Texas
  Tech Red Raiders Womens Basketball", also searched as "Texas Tech Women's
  Basketball", with Lady Raiders as a second mascot, and Iowa State also
  searches "Iowa State Women's Basketball". Re-measured with those (run
  50509633648, 19 requests): 124 upcoming events, the same 12 teams with
  home games (8 or 9 each). The probe names for the other five schools
  (Arizona State, BYU, Cincinnati, Oklahoma State, TCU) added nothing and
  are not kept.
- **Teams with no listed home game today:** Arizona State, BYU, Oklahoma
  State and TCU (9, 6, 2 and 8 away games). Their schools sell home games
  through Ticketmaster Account Manager (Arizona State) or Paciolan (the
  other three), whose games the Discovery API did not return. Their pages
  list their away games. Seller-table rows (0013) for them, and for the
  other Big 12 schools whose own sites link a Paciolan store, are left for a
  follow-up with its own evidence check; until then a listed home game's
  ticket link is the Ticketmaster event, as it was for the SEC before its
  seller rows.
- **Official ticket links (0019),** each fetched 2026-12-19 with a generic
  user agent after checking robots.txt: 13 of 16 schools. Ten are a
  women's basketball or basketball ticket page on the school's athletics
  site, BYU's is its own ticket office site (tickets.byu.edu), and Utah's is
  utahtickets.com, where utahutes.com/tickets redirects. Kansas, Oklahoma
  State and UCF have no women's-basketball-only page, so theirs is the
  school's all-sports ticket page, which lists women's basketball. Arizona,
  Baylor and West Virginia have none: each site's /tickets address
  redirects to its Paciolan store, and its women's basketball page links
  only that store or a resale marketplace.
- **Indexing (0020, 0021), unchanged:** an empty team page is indexed only
  with an official ticket link, so Arizona's, Baylor's and West Virginia's
  pages are `noindex` whenever they list no game; today each lists 16 or
  17. The league page has no ticket link and is indexed while it lists a
  game.
- **Descriptions:** with seven leagues, the home page's and the week-ahead
  page's descriptions no longer fit 155 characters with every full name. The
  home page drops "Updated nightly." when even the short names do not fit;
  the week-ahead page uses the short names ("Big 12", not "NCAA Women's
  Basketball (Big 12)").

**Nightly cost:** 18 more Discovery requests (16 keywords and 2 second
names), inside the 5,000 a day.

**Not verified until after merge:** the first nightly build is the first
time these pages and feeds run on live data, and the home page grows by 16
team links (the page-weight baseline may need the owner's sign-off, as for
the SEC).

**Before the next conference** (the ACC or the Big East, per 0022): the
same check as 0023, three weeks after this deploys: the `/ncaaw-big-12/`
pages indexed and shown in Search Console.

Revisit: re-check the ticket links at the start of next season, and the
four schools with no listed home game after the follow-up seller rows.

*Amended 2026-12-19:* the follow-up seller rows are in 0013. They correct
one line above: Arizona State's single-game tickets are on a
ticketmaster.com page, not its Account Manager store, under the name "Sun
Devil Women's Basketball v <opponent>". Whether its keywords should search
that name is left for a measurement run (0022); it has no seller row.

*Amended 2026-12-19 (owner decision):* Arizona State is also searched as
"Sun Devil Women's Basketball". The owner's bar was that the name must add
attributed Arizona State home games and match no other school, no men's
game and no non-game listing. Run 50521057145 (the 0022 workflow, counts
only, 38 requests) measured the tracked Big 12 and the same roster with the
name added, side by side:

- Arizona State: 9 upcoming attributed events and 0 home games without the
  name; 17 and 9 with it, and all 9 home games are at a venue in Tempe.
- Of its upcoming attributed events, 0 have a name without "women" (a
  men's game would) and 0 name a non-game word such as parking or a pass.
- Every other team's counts are the same in both rosters, and the league's
  unique upcoming events go from 124 to 125: most of the newly found games
  were already listed on the visiting team's page.

The probe roster is not kept. The workflow keeps the three counts it added
for every team (no "women", a non-game word, and home games in a given home
city, Tempe for Arizona State), each a number only. Nightly cost: one more
Discovery request. Arizona State still has no seller row (0013): its home
games now link the Ticketmaster event, which is where its school sends
single-game buyers.
