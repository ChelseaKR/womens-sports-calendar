# Sources, terms, attribution

Read 2026-09-13. Per DECISIONS 0003: a league's schedule is used only if its
published terms permit reuse in a commercial (affiliate-monetised) product.
Unknown means not used. Nobody was contacted — every finding below comes from
fetching the source's own published terms and robots.txt with an identifying
User-Agent (`womens-sports-calendar/0.1 (licence research; +https://github.com/ChelseaKR)`),
one request at a time, ≥1.2s apart. Raw fetched pages are not committed to this
repo (private terms text is not ours to republish verbatim as a full document);
this table quotes the operative clauses and their URLs so the determination is
checkable against the live pages.

## 0. Bottom line

**Every league's own schedule source fails the licence test — either its terms
explicitly ban automated/commercial reuse, or its terms could not be read at
all (JS-rendered, no accessible text).** Zero leagues pass on their own
schedule feed. The Ticketmaster Discovery API is the only source that passes,
and it becomes the *sole* source of game data, not a price overlay joined to a
separately-fetched schedule — see `docs/DECISIONS.md` 0006. **Leagues examined:
9. Leagues in: 0 (own schedule). Games sourced: 100% via Ticketmaster Discovery
API home-game listings, filtered by team keyword.** (WPBL, examined
2026-09-16, is the eighth — licence-wise it is the one outlier with no
restrictive terms found, but it is still not tracked: see its entry in §1 and
`docs/DECISIONS.md` 0011 for the actual, dispositive reason — zero
Ticketmaster coverage. USL W League, examined the same day, is the ninth and
is not tracked either: see its entry in §1 and `docs/DECISIONS.md` 0014 —
too little Ticketmaster coverage across its 96 clubs.)

## 1. League schedule sources — examined, not used

### WNBA

- **What would be taken:** game date/time, teams, venue, from `https://www.wnba.com/schedule`.
- **Machine-readable feed:** none found. The schedule page is JS-rendered; the
  API backing it is not exposed in the page HTML (confirmed by direct fetch —
  the raw HTML contains a `<a href="/schedule">` link and no embedded JSON/ICS).
- **Terms:** `https://www.wnba.com/terms-of-use`, **Last Updated: June 13, 2023**, read 2026-09-13.
  - §1 (OWNERSHIP AND USE RESTRICTIONS): *"You may not, however, distribute,
    reproduce, republish, upload, display, modify, transmit, reuse, repost,
    link to, or use any materials of the Services for public or commercial
    purposes on any other websites or otherwise without the written permission
    of the Operator."* "Basketball Content" is defined earlier in §1 as
    *"video, audio, photos, text, images, statistics, updated scores, logos and
    other intellectual property related to the WNBA and its teams."*
  - §9 (NBA STATISTICS): *"The NBA Statistics may only be used, displayed, or
    published for legitimate news reporting or private, non-commercial
    purposes... the NBA Statistics may not be used in connection with any
    website, product, or service that features a database... of comprehensive,
    regularly updated statistics."*
  - No clause names "automated," "robot," "spider," "scrape," "crawl," or "bot"
    anywhere in the document — but §1's blanket "no public or commercial
    purposes" ban on *any materials* covers a schedule regardless of how it is
    collected.
  - `https://www.wnba.com/robots.txt` returned **HTTP 403** to our identifying
    UA (as did `/terms-of-use` on a second, unrelated fetch) — the site blocks
    non-browser user agents outright, which is itself informative even though
    robots.txt is a courtesy signal, not a licence.
- **Verdict: NOT USED.** §1's blanket commercial-use ban applies to Basketball
  Content generally (schedule facts are not carved out), there is no official
  machine-readable feed, and the only path to schedule data would be scraping
  a site that returns 403 to automated requests.

### PWHL

- **What would be taken:** game date/time, teams, venue, broadcaster, via the
  HockeyTech feed the league's own site embeds
  (`https://lscluster.hockeytech.com/feed/?feed=modulekit&view=schedule&...&client_code=pwhl&key=...`).
  This is the best machine-readable data of any league surveyed — full JSON,
  broadcasters, ticket URLs — and it is the one that fails hardest on terms.
- **Terms:** `https://www.thepwhl.com/en/terms-of-use`, **Last Updated:
  August 25, 2023**, read 2026-09-13.
  - "PWHL Digital Properties" is defined as *"this Website, applications, and
    all materials contained in this Website and/or otherwise accessible via
    other PWHL-controlled products or services or PWHL-operated interactive
    media locations."* The HockeyTech feed is accessed with a key embedded on
    PWHL's own site and scoped to `client_code=pwhl`; it is a PWHL-controlled
    product under this definition even though the JSON is served from
    `hockeytech.com`.
  - Prohibited-uses list, clause **(xi)**: *"use automated scripts to collect
    information from or otherwise interact with the PWHL Digital
    Properties."* — a blanket ban on exactly the kind of fetch a pipeline runs,
    with no size or frequency threshold.
  - Licence grant: *"Except for downloading one copy of the PWHL Digital
    Properties on any single device for your personal, non-commercial home
    use, you must not reproduce, prepare derivative works based upon,
    distribute, perform or display the PWHL Digital Properties without first
    obtaining the written permission of PWHL."*
  - `https://www.thepwhl.com/robots.txt` is permissive (`Allow: /` for `*`),
    and HockeyTech's own `robots.txt` at `lscluster.hockeytech.com` returns
    404 (no file at all) — neither fact grants a licence; clause (xi) governs
    regardless of robots.txt, and HockeyTech itself publishes no terms of its
    own to fall back on.
- **Verdict: NOT USED.** Clause (xi) is a direct, on-point ban on automated
  collection, and the licence is expressly personal/non-commercial. This
  matches `docs/DECISIONS.md` 0003 and the research doc §0 item 1 — accepting
  this ToS as a contract risk was explicitly rejected in favour of the
  Ticketmaster-only design (research §6 Rank 1).
- *Addendum 2026-11-14 (owner decision, `docs/DECISIONS.md` 0006):* light
  reads of thepwhl.com team and ticket pages are allowed, to confirm a team
  name or an official ticket link; schedules and the HockeyTech feed remain
  NOT USED.

### NWSL

- **What would be taken:** game date/time, teams, venue, from
  `https://www.nwslsoccer.com/schedule`.
- **Machine-readable feed:** none found. `https://www.nwslsoccer.com/llms.txt`
  exists but is a one-line site description, not a schedule or a licence. The
  only calendar sync available is a third-party ECAL widget
  (`https://nwslsoccer.ecal.com/`), which carries **its own** terms (below) —
  not the league's.
- **Terms:** attempted at three URLs. `/terms-of-service` → 404.
  `/terms-and-conditions` was not tried directly but `/terms` → **HTTP 200,
  but the page is a JavaScript navigation shell**: the "Terms of Use" section
  renders only a heading and links to sibling policy pages (Privacy Policy,
  Copyright Policy, Anti-Harassment Policy); no clause text is present in the
  fetched HTML. Direct fetch cannot read NWSL's terms at all.
- **Verdict: NOT USED — unknown, not hostile.** Per DECISIONS 0003, unknown
  means not used. This matches the research doc's own finding (§4.3, §8):
  "the league's own site is JS-rendered under terms that could not be read."
  Note for a future re-check: if NWSL ever ships a readable terms page or an
  official feed, re-run this determination — do not infer permission from
  the absence of a readable prohibition.

### ECAL (third-party calendar sync used by NWSL and some WNBA teams)

Checked because it is the only "official-adjacent" calendar path for two
leagues. Not a bypass — it is worse than the leagues' own terms.

- **Terms:** `https://ecal.com/terms-of-use/`, **Last updated 3rd June 2025**.
  - *"HyperKu makes the ECAL service available for your personal use only.
    End Users must not display, distribute, license, perform, publish,
    reproduce, duplicate, copy, create derivative works from, modify, sell,
    resell, exploit, transfer or upload for any commercial purposes, any
    portion of the ECAL service."*
  - *"You agree not to (or permit anyone else to) use any data mining,
    robots, scraping or similar data gathering or collection tools or
    methods in connection with the ECAL service."*
- **Verdict: NOT USED.** Personal-use-only and a blanket automated-collection
  ban, same shape as the leagues it fronts for.

### NCAA women's sports

- **What would be taken:** game date/time, teams, venue — no unified official
  feed exists; NCAA women's schedules are split across ~350 individual school
  athletic sites with no common API. Not pursued as a data source for that
  reason alone (fails the pipeline's own "one source, no per-school scraping"
  design before terms are even dispositive).
- **Terms (for the record):** `https://www.ncaa.com/tos`, **last updated
  February 21, 2023**. *"You may not modify, reproduce, publish, transmit,
  participate in the transfer or sale, create derivative works, use for
  commercial purposes, or in any way exploit, any of the NCAA Content, in
  whole or in part except as provided in these Terms of Service."* Same
  blanket-commercial-ban shape as the others.
- **Verdict: NOT USED.** No unified feed, and the terms would forbid
  commercial reuse of NCAA Content in any case.

### Addendum, read 2026-09-16: NCAA women's basketball specifically is
### re-examined and added (Big Ten only) — the "no unified feed" reasoning
### above was never the actual blocker under this pipeline's model

Re-examined before adding a fifth tracked league, per this repo's
licence-before-bytes rule (`docs/DECISIONS.md` 0003). The 2026-09-13 entry
above bundled two different things under one "NOT USED" verdict: (a) NCAA
Content itself (stats, video, "the NCAA Content") is commercially
restricted by NCAA.com's own terms, and (b) there is no single schedule
feed across ~350 schools. (b) reads as disqualifying on its own, but per
`docs/DECISIONS.md` 0006 **no tracked league's own schedule feed is ever
used** — WNBA, NWSL, PWHL, and AUSL are all tracked despite an identical
"no usable own-site feed" finding, because tracking means querying the
Ticketmaster Discovery API by team name, never reading a league or school's
own site. So "no unified NCAA feed" was never actually the blocker; the
real open questions, unchecked in the original entry, were the ones this
addendum checks:

- **Team identity stability:** unlike AU's non-softball disciplines (weekly
  captain-redraft, no team persists a season), an NCAA women's basketball
  team is a university's program — a fixed name, fixed venue, season after
  season. Structurally this is the WNBA/NWSL/PWHL/AUSL shape, not the
  excluded-AU-disciplines shape. No re-examination needed here; this was
  always true and the original entry didn't turn on it.
- **NCAA's and member schools' own trademark/licensing posture** (checked
  fresh, since this repo has never queried a *governing body plus its
  member institutions* before, only single-operator leagues):
  - `https://www.ncaa.org/sports/2015/4/24/ncaa-org-terms-of-service.aspx`
    (the canonical NCAA.org terms URL found via search), fetched directly
    2026-09-16: **redirects to the NCAA.org homepage (HTTP 302)** — the
    page no longer resolves at that URL, the same "terms page unreachable"
    outcome already logged for NWSL above. A cached rendering of the same
    page (via search, not a direct identifying-UA fetch — flagged, weaker
    provenance than this doc's other entries) shows the same blanket shape
    as every other league: *"No Content may be reproduced, republished,
    uploaded, posted, transmitted, distributed, copied, publicly displayed
    or otherwise used except as provided in these Terms of Use without the
    written permission of the NCAA,"* limited to *"personal, non-commercial
    use."* **This changes nothing** — NCAA.org's site content was never
    going to be read either way, same reasoning as every tracked league.
  - University of Iowa Athletics licensing page
    (`https://hawkeyesports.com/licensing`), read 2026-09-16: *"Any product
    bearing the logos, trademarks, word marks, or having an implied
    association with the University of Iowa must be licensed."* This
    governs **merchandise and marks/logos**, not plain-text naming of the
    team — the site never uses a school's logo, colors, or mascot, only
    the team's name as text, exactly parallel to how this product already
    names "Indiana Fever" or "Chicago Sky" without a WNBA team licence.
  - **Nominative fair use directly covers this.** Trademark counsel
    commentary on NCAA marks (Stites & Harbison, "How to Use the NCAA's
    Trademarks without Getting Sued") states plainly: *"Use of individual
    school names (but not necessarily school colors, school logos or
    school mascots) fall within an exception to trademark infringement law
    referred to as 'nominative fair use.'"* The three-part nominative-use
    test — the product can't be identified without the name, only as much
    of the mark as needed is used, and nothing suggests sponsorship — is
    satisfied by construction: a team-name keyword search plus a plain
    link to that team's own Ticketmaster listing takes only the name, and
    every purchase link leaves our site for Ticketmaster's own checkout
    (no sponsorship implied). **No different exposure than the trademarked
    pro-team names already in this product.**
  - **Verdict on NCAA/school terms: NOT USED, same as every other league.**
    Neither NCAA.org, NCAA.com, nor any school's athletics site is read by
    this pipeline; only its team name is used as a Ticketmaster search
    keyword and displayed as text.
- **Ticketmaster coverage — checked empirically, not assumed** (this is the
  one genuinely new risk this addendum was written to rule in or out:
  college tickets often sell through a school's own box office —
  Paciolan/Evenue systems, visible at e.g. `hawkeyesports.evenue.net` and
  `goduke.evenue.net` — rather than Ticketmaster). Checked via Ticketmaster
  search and direct fetch, all read 2026-09-16:
  - Every Big Ten team checked (6 of 18: Iowa, Ohio State, Indiana,
    Nebraska, Michigan, Rutgers) has its own dedicated Ticketmaster artist
    page titled `"<School> Womens Basketball"` — e.g.
    `ticketmaster.com/iowa-hawkeyes-womens-basketball-tickets/artist/849600`,
    `.../ohio-state-buckeyes-womens-basketball-tickets/artist/849603`,
    `.../indiana-university-womens-basketball-tickets/artist/849606`,
    `.../university-of-nebraska-cornhuskers-womens-basketball-tickets/artist/847390`,
    `.../university-of-michigan-women-s-basketball-tickets/artist/2551036`,
    `.../rutgers-scarlet-knights-women-s-basketball-tickets` (via
    StubHub-indexed search; Ticketmaster's own listing carries an artist
    page too). Iowa's page showed a real dated event (vs. Oregon,
    1/15/26); Duke (ACC, checked for comparison) showed two real dated
    events (vs. UConn 11/28/26 at TD Garden; vs. Washington State
    11/21/26). A direct fetch of Ticketmaster's Rutgers-specific search on
    2026-09-16 returned zero current listings — the artist page exists but
    nothing is on sale yet this early in the season for that program,
    which the pipeline's existing coverage report already treats as a
    normal per-team zero, not an error (`coverage.py`; the same shape as a
    WNBA team with no game found on a given build).
  - **Confirmed as an official channel, not just secondary-market
    listings:** South Carolina's own athletics department (SEC, checked
    for comparison, not tracked) states *"Single-game tickets go on sale
    to the general public via Ticketmaster."* Iowa's own tickets page
    (`hawkeyesports.com/tickets/wbb`) links to its Evenue box office as one
    channel; Ticketmaster independently carries listings for the same
    team regardless, which is all the Discovery API keyword search needs.
  - This is stronger evidence than the AUSL venue spot-check above (two
    venues, inferred plausibility) — six Big Ten programs directly
    confirmed, each with a distinctly-titled artist page, several with
    real forward-dated 2026-27 events. **Ticketmaster coverage for major-
    conference NCAA women's basketball is real, not sparse or
    unreliable**, contrary to the a-priori assumption that college
    tickets mostly sell through university box offices.
- **What changed the outcome:** NCAA women's basketball (Big Ten's 18
  teams for the 2026-27 season) is added as a tracked league
  (`pipeline/src/wsc_pipeline/config.py`, `docs/DECISIONS.md` 0010), same
  Ticketmaster-only pattern as every other league. Team names are
  suffixed "Womens Basketball" in the keyword search — unlike a WNBA/NWSL/
  PWHL/AUSL city-franchise name, a bare school nickname (e.g. "Iowa
  Hawkeyes") is shared across every sport that school fields, and
  Ticketmaster's own artist-page titles already carry the same suffix, so
  this matches the pattern rather than inventing one.
- **What is deliberately NOT added, and why (a real, bounded starting
  scope, not all ~350 Division I programs):** the Big Ten was picked
  because it is the conference checked here with the most direct,
  positive Ticketmaster-coverage evidence (6 of 18 teams spot-checked, all
  with dedicated artist pages) — not because it is uniquely eligible.
  Coverage and team-roster stability for the other ~332 Division I
  women's basketball programs, across ~30 other conferences, has not been
  systematically checked; two non-Big-Ten programs spot-checked for
  comparison (South Carolina, Duke) also show real Ticketmaster inventory,
  suggesting the pattern likely extends to other major conferences, but
  "likely extends" is not the same as checked, and mid-major/low-major
  programs were not sampled at all. NCAA women's sports other than
  basketball (soccer, volleyball, softball, etc.) were not examined for
  Ticketmaster coverage or team-roster stability either. Both remain in
  `LEAGUES_EXAMINED_NOT_INCLUDED`, not a licensing block — see
  `pipeline/src/wsc_pipeline/config.py`.
- **Addendum 2026-11-02, the SEC added:** the same pattern, the same
  licensing position (no NCAA, conference or school site is read), for
  the SEC's 16 teams. It was chosen by a Discovery API count, not a
  spot-check: the counts-only measurement workflow (`docs/DECISIONS.md`
  0022) ranked it first of the candidates measured, and a run on the
  branch that added it found 243 upcoming attributed events for 15 of
  its 16 teams (`docs/DECISIONS.md` 0023).
- **Addendum 2026-12-19, the Big 12 added:** the same pattern and the same
  licensing position (no NCAA, conference or school site is read for
  games), for the Big 12's 16 teams, once the SEC pages were indexed and
  shown (0023's condition). A run on the branch that added it found 124
  upcoming attributed events for all 16 teams (`docs/DECISIONS.md` 0051).
  The schools' sites were read only to find each official ticket page, and
  only where robots.txt allows.

### Unrivaled (3x3 basketball league)

Checked because research §6 idea 1 named it as a candidate league.

- **Terms:** `https://www.unrivaled.basketball/legal/terms-of-use`,
  **Effective Date: 2025-11-19**.
  - *"will not monitor, gather, copy, or distribute the Content... by using
    any robot, rover, 'bot', spider, scraper, crawler, spyware, engine,
    device, software, extraction tool, or any other automatic device,
    utility, or manual process of any kind."*
  - *"you will not: (i) use the Services for any commercial purpose
    (including, without limitation, for purposes of advertising, soliciting
    funds, collecting product prices, and selling products)."*
- **Verdict: NOT USED.** Both an automated-collection ban and an explicit
  commercial-purpose ban, the latter naming "collecting product prices" —
  precisely this product's shape.

### LOVB (League One Volleyball)

Checked for the same reason.

- **Terms:** `https://www.lovb.com/legal/terms-and-conditions`, **Effective
  August 1, 2022**.
  - Licence grant excludes *"(a) sell, resell or use commercially the
    Services or Site Content... (d) use any data mining, robots or similar
    data gathering or extraction methods."*
- **Verdict: NOT USED.**

### Athletes Unlimited

Checked for the same reason.

- **Terms:** `https://auprosports.com/tos/` (last-updated date not printed on
  the page as fetched).
  - *"you will not access the Site through automated or non-human means,
    whether through a bot, script, or otherwise."*
  - *"Engage in any automated use of the system, such as using scripts...
    or using any data mining, robots, or similar data gathering and
    extraction tools."*
  - *"no part of the Site and no Content or Marks may be copied, reproduced,
    aggregated, republished, uploaded, posted, publicly displayed, encoded,
    translated, transmitted, distributed, sold, licensed, or otherwise
    exploited for any commercial purpose whatsoever."*
  - *"Use the Site as part of any effort to compete with us or otherwise use
    the Site and/or the Content for any revenue-generating endeavor or
    commercial enterprise."*
- **Verdict: NOT USED** — for AU's own site/schedule content, same as WNBA
  and PWHL above. This did not, on its own, rule out tracking an
  Athletes Unlimited property the way WNBA/NWSL/PWHL are tracked (via
  Ticketmaster team-keyword search, never the league's own site) — see
  the 2026-09-14 addendum immediately below.

### Addendum, read 2026-09-14: Athletes Unlimited is a multi-sport brand;
### only AUSL (softball) is added as a tracked league

Re-examined before adding a fourth tracked league, per this repo's
licence-before-bytes rule (`docs/DECISIONS.md` 0003).

- **theausl.com terms, checked separately:** `https://theausl.com/terms-of-service/`,
  **Last Updated: August 12, 2025**, read 2026-09-14. theausl.com is
  Athletes Unlimited's own softball-specific site (operated by
  auprosports.com, confirmed via its footer). Its terms carry the same
  two bans as auprosports.com/tos/ above: *"you will not access the Site
  through automated or non-human means, whether through a bot, script, or
  otherwise"* and *"no part of the Site and no Content or Marks may be
  copied, reproduced, aggregated, republished... for any commercial
  purpose whatsoever."* **Verdict: NOT USED**, identical reasoning and
  outcome to the auprosports.com verdict above — AUSL's own site/schedule
  is not read by this pipeline either.
- **What changed the outcome for AUSL specifically:** per
  `docs/DECISIONS.md` 0006, no league's own schedule source was ever
  going to be used — WNBA, NWSL, and PWHL are already tracked leagues
  despite an identical "NOT USED" verdict for their own sites, because
  tracking means querying Ticketmaster Discovery API by team name, never
  reading the league's site. The open question for Athletes Unlimited was
  never licensing (already settled, same as every other league); it was
  whether AU has a *fixed, season-long team roster* to keyword-search
  for, the same way "Indiana Fever" or "Boston Fleet" names a stable
  franchise all season. Checked 2026-09-14:
  - **AUSL (softball):** as of the 2026 season, six **permanent
    city-based franchises** — Chicago Bandits, Carolina Blaze, Portland
    Cascade, Oklahoma City Spark, Utah Talons, Texas Volts — each with a
    real home venue for a full regular season (June 9 – July 20, 2026).
    Source: `https://en.wikipedia.org/wiki/2026_AUSL_season` and
    `https://www.espn.com/mlb/story/_/id/49000604/athletes-unlimited-softball-league-schedule-teams-players`,
    both read 2026-09-14. This is the same shape as WNBA/NWSL/PWHL, so
    AUSL is added as a tracked league (`pipeline/src/wsc_pipeline/config.py`,
    `docs/DECISIONS.md` 0008). Spot-checked that Ticketmaster carries
    inventory at AUSL venues, e.g. Parkway Bank Sports Complex (Chicago
    Bandits) at `ticketmaster.com/parkway-bank-sports-complex-tickets-rosemont/venue/33188`
    and Dell Diamond (Texas Volts) at
    `ticketmaster.com/the-dell-diamond-tickets-round-rock/venue/99114` —
    both read 2026-09-14 — so the same `keyword=<team name>,
    classificationName=Sports` query WNBA/NWSL/PWHL use would plausibly
    surface AUSL events too.
  - **AU basketball, lacrosse, volleyball:** none has fixed franchises.
    Each plays a single-host-city season (e.g. basketball at Nashville
    Municipal Auditorium) where 40-odd athletes are re-drafted onto
    color- or captain-named teams *every week* (basketball's
    Gold Rush/Rhythm/Glow/Eclipse; lacrosse and volleyball the same
    weekly-captain-draft shape). There is no team name that persists for
    a season, so there is nothing stable to hand-author into
    `config.py` or keyword-search on Ticketmaster the way a city
    franchise's name works — a search for a common word like "Rhythm"
    would also be a poor keyword regardless. **Not configured as tracked
    leagues; this is a structural gap, not a licensing one** (their own
    sites were never going to be read either way, same reasoning as
    every other league in this document).

### WPBL (Women's Pro Baseball League)

Checked 2026-09-16 as a candidate further tracked league — its inaugural season
started 2026-08-01, so unlike Unrivaled/LOVB/AU it is a *currently playing*
league, not just announced.

- **What WPBL actually is, confirmed fresh (not assumed):** a real,
  currently operating independent professional women's baseball league (no
  MLB affiliation), co-founded by Justine Siegal, the first woman to coach
  for an MLB organization (then-Oakland Athletics). It is the first
  professional baseball league for women since the All-American Girls
  Professional Baseball League dissolved in 1954. Its inaugural 2026 season
  has four teams with fixed, season-long identities and rosters (players
  drafted centrally in November 2025, signed to one-season contracts, 15
  active + 2 inactive per team) — the same "fixed team roster" shape
  WNBA/NWSL/PWHL/AUSL all have, unlike Athletes Unlimited's other three
  disciplines, which were correctly excluded above for lacking one:
  - Boston Hunters (Boston, MA)
  - New York Heights (New York, NY)
  - Los Angeles Queens (Los Angeles, CA)
  - San Francisco Firebells (San Francisco, CA)

  Structural note: unlike every currently-tracked league, WPBL's 2026 season
  uses a single neutral hub venue — Robin Roberts Stadium in Springfield,
  Illinois — for every game of every team, rather than each team hosting at
  its own city's venue. This does not by itself break the pipeline's query
  mechanism (`pipeline/src/wsc_pipeline/ticketmaster.py` does a team-name
  keyword search with no venue/city filter, so a hub model would not stop a
  match), but it is a real structural difference from the pattern worth
  recording. The league has stated plans to expand to six or eight clubs;
  not evaluated here since only the four 2026 teams currently exist.
  Sources: `https://en.wikipedia.org/wiki/Women%27s_Pro_Baseball_League` and
  `https://www.espn.com/mlb/story/_/id/49533662/2026-womens-pro-baseball-league-where-watch-schedule-more`,
  both read 2026-09-16.
- **Terms:** WPBL's own site carries **no Terms of Use / Terms of Service
  page at all** — `https://www.womensprobaseballleague.com/terms-of-use/`
  and `/terms-of-service/` both → **HTTP 404**, and the footer (fetched
  2026-09-16) links only a Privacy Policy, no separate terms page. The
  Privacy Policy (`https://www.womensprobaseballleague.com/privacy-policy/`,
  no effective date shown, read 2026-09-16) contains no clause on automated
  access, scraping, bots, commercial use, or reproduction/republishing —
  it covers only personal-data handling. `https://www.womensprobaseballleague.com/robots.txt`
  returned **HTTP 200** with a standard, permissive WordPress default
  (`Disallow: /wp-admin/` plus a WPForms block; no blanket disallow, no
  bot-specific rule). This is the **first league in this survey with no
  readable restriction found anywhere** — every other league examined
  either has a blanket commercial/automated-use ban or unreadable terms.
  Per `docs/DECISIONS.md` 0003, "unknown means not used" is about the
  *absence of an affirmative grant*, not about a ban — but there being
  nothing to read at all (no terms page exists to grant or deny) is a
  meaningfully different shape than NWSL's unreadable-JS-shell case, so it
  is called out separately here rather than folded into "NOT USED — unknown"
  language that would imply we found and couldn't parse a page. In any
  case this is **moot regardless of how it's characterized**, per the
  standing rule (DECISIONS 0006): no league's own site is ever read by this
  pipeline, WPBL's schedule included — only Ticketmaster is queried, and
  team names in text are nominative fair use, the same footing every
  already-tracked team name stands on.
- **Ticketmaster coverage — checked empirically, not assumed:** WPBL's own
  tickets page (`https://www.womensprobaseballleague.com/tickets/`, read
  2026-09-16) names its ticketing partner explicitly: single-game tickets
  "starting at $22" and group tickets are sold through **TicketReturn**
  (`ticketreturn.com`), not Ticketmaster — Ticketmaster is not named or
  linked anywhere on that page. Spot-checked Ticketmaster's own search
  directly for all four 2026 teams (100% of the league, not a partial
  sample) plus the bare league name, 2026-09-16:
  - `ticketmaster.com/search?q=Boston Hunters WPBL` → **0 results**
  - `ticketmaster.com/search?q=New York Heights WPBL` → **0 results**
  - `ticketmaster.com/search?q=Los Angeles Queens WPBL` → **0 results**
  - `ticketmaster.com/search?q=San Francisco Firebells` → **0 results**
  - `ticketmaster.com/search?q=WPBL` → **0 results**
  - No listing found for the venue itself either (Robin Roberts Stadium,
    Springfield, IL) under a Ticketmaster venue page.

  Every result returned Ticketmaster's own "no upcoming events" message,
  not merely a thin result. This is a clean, total absence, not a sparse
  one — the opposite of the AUSL spot-check (2026-09-14 addendum above),
  which found real per-venue inventory before AUSL was added.
- **Verdict: NOT ADDED.** Team-identity shape holds up (fixed franchises,
  same as WNBA/NWSL/PWHL/AUSL) and the licence question turns out moot
  either way (no site is ever read, and WPBL's own terms are in any case
  the least restrictive found in this survey). The pipeline's entire data
  model is "Ticketmaster Discovery API event for a tracked team's keyword
  search, or nothing" (DECISIONS 0006) — with confirmed **zero**
  Ticketmaster inventory across all four teams and the league name itself,
  adding WPBL would ship four team pages and `.ics` feeds that can never
  contain a game or a price, which is exactly the "absence rendered as
  emptiness presented as if it were coverage" failure mode this repo
  avoids elsewhere. See `docs/DECISIONS.md` 0011.

### USL W League

Checked 2026-09-16, considered as a further tracked league per the established
WNBA/NWSL/PWHL/AUSL pattern (Ticketmaster team-keyword search, never the
league's own site).

- **Terms:** `https://www.uslsoccer.com/terms-of-use`, **Last Updated: June
  17, 2024**, read 2026-09-16. This single document governs "USL Family"
  properties and explicitly names "USL W-League" in its definition of
  League Entities (*"...the entities operating the USL Championship League,
  Gainbridge Super League, USL League One, USL League Two, USL W-League,
  USL Academy, USL Youth"*). `uslwleague.com` carries no separate terms
  page of its own (checked; no terms link surfaced in its footer/nav), so
  this is the operative document for the W League too.
  - Automated-collection ban: *"use or attempt to use any engine, software,
    tool, agent or other device or mechanism (including, without
    limitation, browsers, spiders, robots, avatars or intelligent agents)
    to navigate or search the Services to harvest or otherwise collect
    information from the Services to be used for any commercial
    purpose"* — on point for a pipeline that would fetch and republish
    schedule data commercially.
  - Content licence: *"You may download one copy of each piece of Content
    from the Services to any single computer for your personal,
    noncommercial use only"* — "Content" is defined broadly (*"video,
    audio, photos, text, images, user interfaces, graphics, statistics,
    updated scores, news, ... logos and all copyrights and intellectual
    property"*) and, read plainly, covers a published schedule.
  - "USL Statistics" (a narrower defined term) carries its own explicit
    commercial ban: *"the USL Statistics may not be used in connection
    with any sponsorship or commercial activity"* — same shape as WNBA §9.
  - `https://www.uslwleague.com/robots.txt` is largely permissive to a
    generic UA (`Disallow: /documents`, `/assets`, `/news-sections`, and a
    handful of other paths; no blanket ban) but separately disallows a
    specifically-identified bot (`008`) from the whole site — informative,
    not a licence, per this doc's standing practice.
- **Verdict on the league's own site: NOT USED**, same reasoning and outcome
  as every other league in this document — and moot, per
  `docs/DECISIONS.md` 0006: no league's own schedule source was ever a
  candidate, because tracking means a Ticketmaster Discovery API keyword
  search per team, never a read of the league's site. This confirms the
  standing rule applies here too; it is not, on its own, why USL W League
  ends up untracked — see the addendum immediately below.

#### Addendum, read 2026-09-16: USL W League NOT added — Ticketmaster
#### coverage, not licensing, is the blocker

Per this repo's licence-before-bytes rule, licensing was checked first and,
as above, is moot (same as AUSL's addendum above). The open question was
the same one AUSL settled affirmatively: does this league have a stable set
of team names to keyword-search, and does Ticketmaster actually carry
inventory for them? Both parts were checked here and both come back
negative at a scale that rules the league out entirely, not just a subset
of it.

**1. Roster size and volatility.** The 2026 USL W League season fields **96
clubs across 16 divisions in 4 conferences**, per
`https://www.uslwleague.com/league-teams` and
`https://en.wikipedia.org/wiki/2026_USL_W_League_season` (both read
2026-09-16) — a near-exact match between the two sources (95–96 clubs; the
one-name discrepancy is `Tallahassee Reckoning` vs `TLH Reckoning`, the
same club under two abbreviations). The league added 15 expansion clubs for
2026 alone and created an entirely new "Northeast Division" from scratch —
the "large and somewhat volatile roster" this league is known for,
confirmed rather than assumed.

**2. Ticketmaster spot-check.** 16 clubs were sampled across all four
conferences (2026-09-16, via `ticketmaster.com` artist/venue pages and web
search — same method as the AUSL venue spot-check above), deliberately
mixing clubs affiliated with an existing pro men's team (the *best case*
for Ticketmaster coverage, since those clubs' parent organizations already
run Ticketmaster inventory for the men's side) with small independent
clubs:

| Club | Division | Ticketmaster finding |
|---|---|---|
| Detroit City FC (Women's Team) | Great Forest (MI) | Has a distinct TM artist page (`artist/2854323`) — but **0 events listed**: "we couldn't find any upcoming matches" |
| Hartford Athletic | Northeast | TM artist page active with 7 upcoming events — **all are the men's USL Championship team's games** (Las Vegas Lights, Louisville City, etc.); zero W League fixtures despite the club fielding a W League team |
| Indy Eleven | Valley | Men's team has a full TM artist page; actual **W League tickets are sold via GoFevo** (`gofevo.com/group/indyelevenwleaguetickets2026`), a separate platform, per the club's own ticket page |
| Charlotte Eagles | South Central | TM artist page exists (`artist/857382`) — **0 events listed** |
| One Knoxville SC | South Central | TM results return only the unrelated men's USL League One club; no distinct W League listing found |
| Oakland Soul SC | Nor Cal | Not on Ticketmaster; SeatGeek is the club's stated ticketing partner |
| Minnesota Aurora FC | Heartland | No confirmed direct TM Discovery listing; primary ticketing is the club's own site / SeatGeek |
| Union FC Macomb | Great Lakes | Not on Ticketmaster; own site, StubHub, SeatGeek |
| Sioux Falls City FC | Heartland | Not on Ticketmaster; sold directly on the club's own site |
| Long Island Rough Riders | Metropolitan | Not on Ticketmaster; sold via vivenu |
| Racing Louisville FC (W League team) | Valley | Not on Ticketmaster; SeatGeek exclusively — **and this name collides with the already-tracked NWSL team of the same name** (see item 3) |
| NC Courage U23 | South Atlantic | Not on Ticketmaster; Vivid Seats resale listing only, no confirmed primary listing — **also collides with the already-tracked NWSL "North Carolina Courage"** |
| Snohomish United | Northwest | Not on Ticketmaster; sold via vivenu |
| Tacoma Galaxy | Northwest | Not on Ticketmaster; sold via vivenu |
| Virginia Beach United | Chesapeake | Not on Ticketmaster; sold on the club's own site |
| Carolina Ascent FC | *(not W League)* | Ticketmaster does list this club, but it plays in **USL Super League**, a separate fully-professional league — not a W League club at all; surfaced here as a name-confusion hazard, not counted as a coverage data point |

**Result: 0 of 15 genuine USL W League clubs sampled had a confirmed,
correctly-scoped, current Ticketmaster listing.** The three clubs with any
Ticketmaster artist page at all (Detroit City FC, Hartford Athletic,
Charlotte Eagles — not coincidentally, the three most affiliated with an
existing pro men's team) either return zero events or return only the
men's team's games. That is a worse failure mode than plain absence: a
naive team-keyword query against these would either silently return
nothing (fine, matches every other league's "no game found" path) or
silently return the wrong team's games mislabeled as this product's
women's-league data. `pipeline/src/wsc_pipeline/ticketmaster.py`'s
query-matching logic is out of scope for this change, but this finding is
worth a note for whoever next touches that matching logic.

**3. Roster-name collisions with already-tracked leagues.** At least two
2026 USL W League clubs are named identically, or near-identically, to
teams this product already tracks under NWSL: **Racing Louisville FC** (an
NWSL franchise already tracked; the W League club is a developmental
affiliate side sharing the exact same name) and **North Carolina Courage
U23**, which overlaps enough with the tracked NWSL **North Carolina
Courage** to make a keyword search ambiguous even before coverage is
considered. This would need its own resolution even in a world where
Ticketmaster coverage were otherwise solid — it isn't, so it is recorded
here but not acted on further.

**Verdict: NOT ADDED.** Unlike AUSL (where the licence question was the
only open one, and it resolved in favour of tracking once six stable
franchises and confirmed Ticketmaster venue inventory were both in hand),
USL W League fails the second, empirical test this repo requires before
adding any league: Ticketmaster coverage was checked, not assumed, across a
representative sample spanning the league's best case (pro-affiliated
clubs) to its typical case (independent local clubs), and it came back
essentially empty. Given 96 clubs and this sample's uniform result, no
scoped subset (the way NCAA scoped to Big Ten, or AUSL scoped to six
franchises) presents itself — there is no cluster of USL W League clubs
with confirmed live Ticketmaster inventory large enough to justify a
tracked-league entry. This is a coverage finding, not a licensing one
(licensing was moot here exactly as it is for every other tracked league);
revisit only if Ticketmaster's own listings for these clubs change, not by
re-reading the league's terms.

## 2. Ticket data and prices — Ticketmaster Discovery API

- **What we take:** event id, venue, date/time (with TZID), price range
  (`priceRanges[].min/max/currency`), event purchase URL — nothing else.
- **Terms:** `https://developer.ticketmaster.com/support/terms-of-use/`
  ("General Terms of Use – The Ticketmaster Developer Portal"), **Last
  Updated: June 27, 2023**.
  - Prohibited: *"Sell, lease, or sublicense the Ticketmaster API or access
    thereto or derive revenues from the use or provision of the Ticketmaster
    API, whether for direct commercial or monetary gain or otherwise, except
    as set forth below."* The document does not spell out what "below"
    refers to; read together with the FAQ's affiliate-programme section
    (next bullet), this is treated as preserving the officially operated
    Impact affiliate programme as the sanctioned revenue route — not as
    banning affiliate commission. **This is an inference, not a verbatim
    guarantee** — flagged as the one interpretive judgment call in this
    table.
  - Prohibited: *"Use the Ticketmaster API for any application that
    replicates or attempts to replace the unique essential user experience
    of Ticketmaster.com or the Ticketmaster apps."* We never sell tickets
    ourselves; every purchase link leaves our site for Ticketmaster's own
    checkout. Compliant by construction.
  - Storage: *"Cache or store any Event Content other than for reasonable
    periods in order to provide the service you are providing."* A nightly
    rebuild (DECISIONS 0001) that replaces yesterday's data is "reasonable
    periods... to provide the service." Since DECISIONS 0027 the calendar
    feeds also keep a played game's published entry for 120 days after it
    starts, so a subscriber's calendar keeps the season's games; the pages
    still show only what Ticketmaster lists. That retention is the service
    a season calendar provides, and is read as a "reasonable period". **This
    is an interpretive judgment, not a verbatim permission.**
  - Sublicensing: the license is *"non-sublicenseable"*, and Event Content
    is *"owned by the organizers and/or Ticketmaster"*. Since 2026-11-03
    (DECISIONS 0024) the site no longer publishes the per-league and
    per-team JSON files, which were a bulk copy of every listed event; the
    pages and feeds are the service. Only `data/site.json` (counts, no
    event) is published.
  - Obligation: *"Remove from your application within 24 hours any Event
    Content or other information or tickets that the owner asks you to
    remove."* Besides the nightly rebuild dropping anything Ticketmaster
    itself stops returning (from the pages at once, and from the feeds
    120 days after the game starts, DECISIONS 0027), there is a per-event
    switch since 2026-10-17:
    an event id added to `REMOVED_EVENTS` in
    `pipeline/src/wsc_pipeline/config.py` is left out of every page, feed
    and data file even while Ticketmaster still lists it, a played game the
    feeds keep included, and a manual re-run of the pages workflow
    publishes the removal (ADR 0006). **Still
    an open item**: Chelsea needs a reachable contact channel (e.g. an email
    in the site footer) so such a request has somewhere to land; see §6.
  - Rate limiting: *"we reserve the right to rate limit or block
    applications that make a large number of calls to the API that are not
    primarily in response to direct user actions."* Our nightly batch fetch
    is not per-visitor-triggered, so we stay well under the numeric quota
    (below) and keep requests to the minimum needed for one nightly build.
  - No clause anywhere in this document, the FAQ, or the Discovery API
    reference restricts displaying price ranges, requires "Powered by
    Ticketmaster" branding, or mandates a logo/link-back — searched for
    "price," "powered by," "attribution," "logo," "trademark": only generic
    IP-ownership boilerplate found. We attribute anyway (§4) because it is
    honest, low-cost, and the affiliate relationship depends on it.
- **Rate limit:** `https://developer.ticketmaster.com/support/faq/` — *"By
  default, all applications are granted access to our Public APIs, which
  come with a quota of 2 requests per second and 5000 requests per day."*
  The Discovery API reference and Getting Started pages both instead state
  *"The default quota is 5000 API calls per day and rate limitation of 5
  requests per second."* **The two official pages disagree (2 vs 5 req/s);
  5000/day agrees everywhere.** Per the crawl-budget constraint below, the
  pipeline self-limits to **1 request/second**, under both published
  numbers, and reports actual calls made and bytes received every run (§3 of
  `pipeline/`).
- **Verdict: USED**, for schedule (home games), venue, date/time, and price
  range — this is the sole data source in this product (see §0). Discovery
  API events for each of our tracked teams stand in for the league schedule
  itself, since no league passed §1.

## 3. Ticketmaster affiliate programme (via Impact)

- **Source:** FAQ "Affiliates" section (same page as above) plus
  `https://developer.ticketmaster.com/partners/distribution-partners/affiliate-sign-up/`.
- **How it works:** *"Upon approval into the program, Ticketmaster will
  provide eligible publishers with... An Impact publisher ID. An API key or
  other content tools to access the Discovery API or Discovery Feed... you'll
  use your Impact publisher ID to wrap destination URLs in Impact click
  tracking... If you opt to utilize our API or Feed, this click tracking
  will be automatically applied to your links once you add your affiliate
  publisher ID to your developer account."*
- **What this means for us:** once Chelsea's Ticketmaster developer account
  carries the Impact publisher ID, the `url` field the Discovery API already
  returns per event **is** the affiliate link — Impact tracking is applied
  server-side by Ticketmaster, not by any script or wrapper we write. The
  site renders `event.url` as a plain `<a href>`; the link itself needs no
  script and sets no cookie on our side (DECISIONS 0002). The pages' Google
  Analytics (DECISIONS 0012) only observes a click on it, never wraps or
  rewrites it. This is the entire monetisation mechanism.
- **How the site treats a wrapped URL (DECISIONS 0018, addendum
  2026-10-17):** the build recognises an Impact tracking link by its
  `/c/<n>/<n>/<n>` path on any host, or by a host on one of Impact's shared
  domains, and reads the destination from its `u` parameter. On the pages,
  such a link gets `rel="sponsored noopener"` and a visible "Paid link"
  label, and the footer and `/privacy/` disclose it (the page's link is
  also `buy.url` in the page's record, which the page is rendered from). The
  `.ics` feeds never carry it: they carry the decoded destination, or no
  ticket link when there is none, as does `ticket_url` in the page record,
  and `make validate-ics` refuses a feed with a tracking link.
- **Revenue rule:** *"Our program rewards partners based on actual sales
  generated, not just traffic referrals."* *"Ticketmaster does not provide
  commission for primary ticket sales during presales or within the initial
  24 hours following a public onsale."* Commission rate: not published
  anywhere reachable (research §8; still unverified here).
- **Approval is discretionary:** *"Is the Ticketmaster affiliate program
  right for me? ... websites and apps capable of bringing distinct and
  unique audiences to Ticketmaster's Marketplace... we invite you to submit
  an application."* Sign-up is a form (linked above); nobody was contacted to
  produce this table, and the form itself is Chelsea's step, not ours (§6).
- **Verdict: USED as the sole monetisation mechanism**, per DECISIONS 0002
  and 0004.

## 4. Attribution shown on the site

No source above contractually requires attribution text (none was found for
Ticketmaster; the leagues are not used at all, so their attribution
requirements are moot). The site footer nonetheless credits Ticketmaster by
name and links to its terms, because the product depends entirely on its API
and affiliate programme and because the accessibility/attribution footer is
part of this repo's own design (`docs/DECISIONS.md`, README). See
`site/` for the rendered footer.

## 5. Summary table

| Source | What we'd take | Schedule reuse OK? | Why | Rate limit / attribution |
|---|---|---|---|---|
| WNBA official site | schedule | **No** | ToS §1 blanket "no public or commercial purposes"; no machine-readable feed; robots.txt/terms 403 to automated UA | — |
| PWHL (HockeyTech feed) | schedule, broadcaster | **No** | ToS clause (xi) bans "automated scripts"; personal non-commercial licence | — |
| NWSL official site | schedule | **No — unknown** | Terms page is a JS shell, unreadable; no machine-readable feed | — |
| ECAL (NWSL/team calendar sync) | schedule | **No** | Personal-use-only + explicit data-mining/robots ban | — |
| NCAA women's (own site/feed) | schedule | **No** | No unified feed; ToS bans commercial exploitation of NCAA Content | — |
| Unrivaled | schedule | **No** | Automated-collection ban + explicit "commercial purpose... collecting product prices" ban | — |
| LOVB | schedule | **No** | Commercial-use + data-mining/robots ban | — |
| Athletes Unlimited | schedule | **No** | Automated-access ban + commercial-exploitation ban | — |
| WPBL | schedule | **No — moot** | No terms page exists at all (least-restrictive site found, but no league site is ever read); **not tracked anyway — zero Ticketmaster coverage across all 4 teams, confirmed 2026-09-16** | — |
| USL W League (uslsoccer.com terms) | schedule | **No** | Automated-collection-for-commercial-purpose ban + personal/noncommercial content licence; moot anyway — not added regardless, for coverage reasons (see §1 addendum) | — |
| **Ticketmaster Discovery API** | event id, venue, date/time, price range, purchase URL | **Yes — sole source** | No ban on affiliate-monetised display of price ranges; nightly caching is "reasonable periods"; we never replicate Ticketmaster.com | 1 req/s self-imposed (published: 2–5 req/s conflicting, 5000/day agreed); attribution shown though not required |
| Impact (Ticketmaster affiliate) | plain affiliate URL, applied server-side to `event.url` | **Yes** | Sanctioned monetisation route per TM's own FAQ | Impact publisher ID configured in TM developer account; approval discretionary |

**Leagues examined: 9 (WNBA, PWHL, NWSL, NCAA women's, Unrivaled, LOVB,
Athletes Unlimited, WPBL, USL W League). Leagues whose own schedule is used:
0.** All game, venue, date, and price data in this product comes from the
Ticketmaster Discovery API, per league via team-name filtering — see `docs/DECISIONS.md`
0006 and `pipeline/README.md` for the mechanism. WPBL is examined but not
tracked: see its §1 entry — the blocker is zero Ticketmaster coverage, not
licensing.
USL W League is examined but not tracked for the same kind of reason: a
16-club Ticketmaster spot-check across its 96 clubs found none with
confirmed, correctly scoped coverage (§1 addendum, dated 2026-09-16).

## 6. What remains unknown

- Ticketmaster affiliate commission rate — not published anywhere reachable
  without an approved account.
- Whether Impact/Ticketmaster affiliate approval will be granted to a new,
  no-traffic site — the FAQ says approval is discretionary.
- How a Ticketmaster 24-hour content-removal request reaches us — no
  contact channel exists yet; needs an owner decision (§2). Once a request
  is in, the event id goes into `REMOVED_EVENTS` in
  `pipeline/src/wsc_pipeline/config.py` and the pages workflow is re-run
  (ADR 0006).
- Whether NWSL's terms, if ever machine-readable, would permit schedule
  reuse — currently unknowable, re-check if the page changes.
- SeatGeek and other secondary ticket sources were not evaluated; out of
  scope per DECISIONS 0004 (Ticketmaster Discovery only).
