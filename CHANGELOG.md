# Changelog

All notable changes to Next Home Game (this repository) are recorded here.
The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/).
No version has been released yet (see #7); everything so far is under
Unreleased, and it is what runs live at https://nexthomegame.com.
The repository was republished as a new public repository on 2026-09-18;
pull request numbers up to #38 below refer to the original, which is now
archived and private.

## [Unreleased]

### Added

- Big 12 women's basketball is the seventh league: a league page, 16 team
  pages, `.ics` feeds, the Atom home-game feed and sitemap entries. A
  Discovery API run on the branch found 124 upcoming games for all 16 teams,
  12 of them with home games. 13 teams link their school's ticket page;
  Arizona, Baylor and West Virginia have none on their school's own site.
  Kansas ignores Arkansas games (DECISIONS 0051).
- Nine Big 12 schools' home-game ticket links go to the Paciolan store their
  own athletics site links: BYU, Colorado, Houston, Kansas State, Oklahoma
  State, TCU, Texas Tech, Utah and West Virginia (DECISIONS 0013, amended
  2026-12-19). Arizona State and Cincinnati keep the Ticketmaster event
  link.
- Arizona State's home games are listed: Ticketmaster names them "Sun Devil
  Women's Basketball v <team>", which is now searched too. A measurement run
  found 9 upcoming home games, all in Tempe, where there were 0 (DECISIONS
  0051, amended).
- A draft Accessibility Conformance Report, `docs/a11y/ACR.md`, based on the
  VPAT 2.5 Rev WCAG edition: every WCAG 2.2 A and AA criterion, with the
  evidence for each and the human screen-reader walkthrough still to do.
- `make a11y` runs axe a second time in the dark color scheme on every page,
  and checks WCAG 1.4.12 text spacing at 320 CSS px; each check first proves
  it catches a planted defect.

- An about page, `/about/`, linked from every page's footer: what the site
  covers, where its games come from, who makes it, how it earns money and
  how to reach her. Every statement on it comes from what the site already
  says elsewhere (DECISIONS 0043).
- `/contact/` and `/support/`, which returned the 404 page, now send the
  visitor to `/about/`, which says how to reach the site's maker. Each is a
  noindex page with a plain link to `/about/` and a meta refresh to it, and
  neither is in the sitemap (DECISIONS 0049).

### Changed

- The four share-image alt texts (og:image:alt and twitter:image:alt) quote
  the image's words in American double quotes, “Your next home game.”,
  instead of single quotes.

- Team and league pages' Google Calendar step names the control, "Add other
  calendars (+)", instead of "the + icon" (WCAG 1.3.3), as the help page
  already did. The accessibility page says axe runs in both color schemes.

- An empty WNBA team page waiting for next season is now titled "<team>
  schedule 2027: in your calendar once listed" instead of "add it to your
  calendar" (DECISIONS 0046). Nine pages change; Washington Mystics and
  Golden State Valkyries are too long for it and keep their titles.
  Descriptions, pages with games and other leagues' empty pages are
  unchanged. This ends the planned 28-day read of empty WNBA titles (0037)
  early.

### Security

- A game's ticket link is shown only when it is an https address on a
  listed host: Ticketmaster's own sites and the official seller and ticket
  pages this repository already records. Any other link is left out and the
  game is still listed, on the pages, in the structured data and in the
  calendar feeds, including the played games a feed keeps. The feed
  validator refuses a build that carries any other link, and the coverage
  report counts the links left out. Every link in the live feeds on
  2026-11-17 already met the rule (DECISIONS 0044).

### Fixed

- With WCAG 1.4.12 text spacing at 320 CSS px, the home page no longer
  scrolls sideways: a word that cannot fit its line (the all-games feed
  address, a long league name, the "not included" list) now breaks.
  League rows have a space between the league and its game count in the
  markup, so the link's name ("WNBA 8 upcoming games") no longer depends on
  the browser adding one.

- Each Atom feed's own `<updated>` is now the time the build read the
  listings, the `fetched_at` of `data/site.json`, not its newest game's
  start: on 2026-11-19 `all.atom` said 2027-04-14, a date in the future that
  some feed readers sort oddly. Each entry's `<updated>` is still its game's
  start, as the feed's subtitle says.
- One failed request while re-reading last night's calendar feeds no longer
  stops the nightly update. A read that times out, cannot connect, or gets
  HTTP 429 or 5xx is tried up to three times, 2 s and 4 s apart, before the
  publish guard treats that feed as unreadable and refuses the build as
  before; a 404 is never retried (DECISIONS 0045). On 2026-11-18 one HTTP
  503 held every league's listings back for about 13 hours.
- A postponed home game no longer leads a team page's "Next home game" box,
  opening sentence and search description while a later home game is
  listed: Ticketmaster may still show the date it was moved from. It leads
  only when it is the only home game listed, with its status, as before.
  League pages no longer name a cancelled or postponed game as "the next
  game", and a team with no home game listed no longer leads its "Next game,
  away" box with a cancelled one.
- A ticket link's name says the game's status: a screen reader's list of
  links reads each link alone, and a link to a cancelled game said nothing
  of it ("... 7:00 PM PDT (Cancelled)"). A game with no date reads
  ", date TBD" where it read "on Date TBD", in the table and in the
  next-game button ("Buy tickets for A vs B, date TBD, from AXS ...").
- The calendar feeds are smaller: each venue time zone's block now lists the
  clock changes for the years its games fall in, not every change from 1970
  to 2038 (about 0.6 KB a zone instead of 2.7 KB). The live Ottawa Charge
  feed was 24.6 KB for 23 games, about 8 KB of it its three zones' time-zone
  blocks. Events, UIDs and times are unchanged.
- On a phone, the games tables on team, league and "This week" pages list
  one game under another (date, matchup, venue, ticket link) instead of
  scrolling sideways: at 375 px the ticket link was off screen with nothing
  to say it was there. The tables keep their column headers for screen
  readers, and the accessibility check now fails any box that scrolls
  sideways at 320 px.
- In a forced-colors (Windows contrast) theme, the next game's ticket button
  keeps a button outline and the date chip its box; both had lost every
  edge.
- Team lists (home page, league rosters, "More ... team schedules") are in
  A to Z order. The WNBA and AUSL lists were in the order teams were added.
- A team page's "as of" date is the Pacific date the "Listings as of" line
  beside it gives; a build run in the Pacific evening said the next day.
- A game with no date reads "Date TBD (not yet in the calendar feed)", no
  longer "Date TBD (date TBD — not yet in the calendar feed)".
- The four PWHL expansion teams go by the names the league announced on
  2026-11-10: Detroit Clutch, Hamilton Havoc, San Jose Sea Lions and Vegas
  Vanguards (DECISIONS 0041). Since Ticketmaster renamed their listings, the
  Detroit and San Jose pages and feeds had lost every home game, and games
  between two renamed teams were in no calendar. Each team is searched under
  its new name, its old "PWHL <city>" name and the French name Ticketmaster
  uses. Each moves to a new address (/pwhl/detroit-clutch/ and so on); its
  old feed is still published, byte for byte, and its old page points to the
  new one, as for the Houston Comets. Each page says what the team used to
  be called, and its official ticket link goes to the team's new ticket page.

### Added

- League pages list the next home game for each team, under the team
  roster: each team, A to Z, linked to its page, with the game that page
  leads with (date and time as the games table shows them, the status in
  words, the opponent when Ticketmaster names one), or "no home game listed
  by Ticketmaster". A build that fetched nothing shows no list.
  `site_data.LEAGUE_NEXT_HOME_LIST` turns it off.
- The nightly publish guard flags a team that loses more than half of its
  upcoming games (and has at least three) without losing all of them: a
  FLAGGED line in the coverage report and the job summary, and a warning
  annotation on the run. The build still publishes (DECISIONS 0042). This is
  how the PWHL expansion teams' renamed listings went unnoticed from
  2026-11-12.

### Changed

- The home page's list of every team names college teams as fans search
  them ("Iowa women's basketball"), as the league pages already do.

- League pages open with the next game Ticketmaster lists, and their search
  descriptions name it (DECISIONS 0040). College teams are linked and named
  as fans search them ("Purdue women's basketball") in league rosters, the
  "more teams" lists and the no-home-game note. Titles are unchanged.
- Search descriptions follow the 2026-11-08 Search Console data (DECISIONS
  0038): an empty WNBA page's description says no next home game is listed
  yet, and the home page's description names the next listed home game.
  Women's basketball titles are held until the #94 titles can be judged. Also
  fixed: "Women Basketball" left on an opponent, "PWHL Detroit (PWHL)",
  a Golden State Valkyries title without its calendar words, and a South
  Carolina description without "schedule".

### Added

- A game with a published date but no published time now gets SportsEvent
  markup too, with its date alone as the start (DECISIONS 0030, amended
  2026-11-06). Timed games keep their exact start with the venue's UTC
  offset; a date-TBD game still gets no event, and no time is ever filled in.
- A calendar help page at `/help/` (DECISIONS 0036): how to subscribe in
  Apple Calendar on iPhone, iPad and Mac, Google Calendar, Outlook.com and
  Outlook for work or school; how to unsubscribe; how often each app says it
  updates a subscribed calendar; and why a game can be missing (one source,
  Ticketmaster's public listings, and teams that sell elsewhere). Every
  page's header and footer link it, and each team and league page's "Other
  calendar apps" box points to it.
- Missouri women's basketball is in the seller table as Ticketmaster
  Account Manager, the school's own store, whose games never reach the
  Ticketmaster listings this site reads. Its page now says so and links
  that store, instead of promising games that cannot appear
  (DECISIONS 0013).
- A new look, "Floodlight" (DECISIONS 0035): scoreboard black with one
  floodlight-lime highlight, a ticket for the brand mark (now visible on the
  header), a ticket-shaped next-game card with a tear line, and a warm black
  dark mode. The favicon, touch icon and social cards are re-rendered in it.
  Every page's header links "Leagues" and "This week", and the home page
  lists the leagues before the all-games feed. URLs, titles, H1s and meta
  descriptions are unchanged.
  It also fixes a link that could not be seen: on a team page whose seller is
  not Ticketmaster, the "Check ... for home games" link in the empty
  next-game card was drawn in the card's own color.
- A manual, counts-only `measure-gap` workflow compares each team's upcoming
  home games on its Wikipedia article page with the home games the site
  finds on Ticketmaster, and how often the two agree on date and venue
  (bar: 95%). Nothing from Wikipedia is published; the nightly build, site
  and feeds are unchanged (DECISIONS 0034).
- Each game's `SportsEvent` markup names its two teams as `performer`, and,
  when the page's "Buy tickets" link goes to the game's own Ticketmaster
  listing, an `offers` holding only that listing's URL. No price,
  currency or availability is ever stated. A game sold through a team's
  seller page, or cancelled, has no offer (DECISIONS 0030).
- Every page's footer says "Next Home Game is independent and is not
  affiliated with any league, team or Ticketmaster.", the sentence the Atom
  feeds already carry (DECISIONS 0024).
- A plain-language terms of use page at `/terms/`, linked from every page's
  footer beside the accessibility statement and listed in the sitemap with
  its own `TERMS_UPDATED` date. It names who runs the site, says it is not
  affiliated with any league, team or seller, that the Ticketmaster schedules
  can be wrong or late, that ticket purchases are between the buyer and the
  seller, and sets California law. Its affiliate paragraph follows the same
  switch as the footer note, so it says "commission" only when a link can
  earn one. Not reviewed by an attorney.
- SEC women's basketball is the sixth league: a league page, 16 team pages,
  `.ics` feeds, the Atom home-game feed and sitemap entries. A Discovery API
  run on the branch found 243 upcoming games for all 16 teams. 15 teams
  link their school's ticket page; Georgia has none that could be verified.
  The participant check now treats "Women's" and "Womens" as the same word,
  and SEC teams ignore other schools named "<direction> <School>"
  (DECISIONS 0023).
- The `measure-leagues` workflow also counts Ticketmaster listings for the
  Big Ten, SEC, ACC, Big 12 and Big East women's tournaments and for NCAA
  tournament sessions, by keyword, including how many name a tournament and
  how many would match a tracked school. Counts only; the nightly build is
  unchanged (DECISIONS 0032).
- A manual `measure-leagues` workflow counts, with the site's own search and
  attribution code, how many upcoming Ticketmaster events SEC, ACC, Big 12 and
  Big East women's basketball, Major League Volleyball, Unrivaled and LOVB
  would get. It writes counts only to the job summary and an artifact, and
  never builds or deploys the site (DECISIONS 0022).
- Every team page has a "Get <team> tickets" link to the team's own ticket
  page (the school's, for Big Ten teams), and each league page links the
  league's, even when no game is listed. Each address was checked against
  the league's or team's own site on 2026-10-31; Rutgers has no link because
  no women's basketball ticket page could be verified. Links are plain, with
  an empty per-host affiliate setting for later (DECISIONS 0019). A click
  sends the GA4 `ticket_click` event with `official: true`. Feeds and data
  files are unchanged.
- After each production deploy, the pages that are new or changed since the
  previous deploy are announced to IndexNow (https://www.indexnow.org/documentation)
  so search engines can crawl them sooner. The list comes from comparing the build's `lastmod.json` with the live one. Only https URLs on this site's own
  host, only built pages without a robots noindex, at most 10,000 a request. A
  failed or refused announcement logs a notice and never fails the deploy. No
  secret is involved; the key file served at the site root is public by design.

### Changed

- Page titles and meta descriptions follow what Search Console shows fans
  typing (DECISIONS 0037): an empty WNBA page reads "<team> schedule 2027",
  as "phoenix mercury schedule 2027" is typed; other empty pages name the
  calendar and, when the page has one, the team's official ticket page; an
  away-only page no longer says "every home and away game"; and
  descriptions run 120 to 155 characters, with the opponent's "women's
  basketball" suffix dropped in every spelling Ticketmaster uses.
- Games tables: the box that scrolls sideways on a phone can now be reached
  with the keyboard and is named by its table's caption. Each row's ticket
  link now reads "Tickets (Ticketmaster)" (or the team's own seller), and the
  matchup and date are in hidden text inside the link for screen readers. The
  next-game hero keeps its full sentence.
- The "Listings as of" line reads "Thursday, Nov. 5, 2026, 12:25 AM PT" (US
  order, Pacific time) instead of "Thursday 5 November 2026, 08:25 UTC".
- Privacy page, footer and README no longer say the calendar feeds are "never
  tracked" or carry "no tracking". They now say what is measured (Google
  Analytics counts clicks on calendar-subscribe links on pages) and what is
  not (the feeds carry no analytics, so a calendar app's re-fetches are not
  measured). American spellings on the privacy and accessibility pages and in
  the README.
- The Connecticut Sun are now the Houston Comets, at /wnba/houston-comets/
  and /ics/wnba/houston-comets.ics. The old feed address keeps publishing
  the same feed, the old page points to the new one, and the official ticket
  link goes to comets.wnba.com (DECISIONS 0033).
- A team page's first sentence now states the next home game in the name
  fans search: "The next USC women's basketball home game is against Utah
  State Aggies at Galen Center in Los Angeles, CA, on Sunday, November 8,
  2026, at 5:00 PM PST." It used to open with the Ticketmaster keyword and
  the league's long name ("Every USC Trojans Womens Basketball (NCAA
  Women's Basketball (Big Ten)) game Ticketmaster lists..."). A page with
  no listed home game says so, with the date Ticketmaster was checked, and
  a build that did not check says nothing about games. No opponent, venue,
  date or time is filled in when Ticketmaster did not publish it
  (DECISIONS 0025).

- The site no longer publishes `data/<league>.json` or
  `data/<league>/<team>.json`, a bulk copy of every Ticketmaster event. Only
  `data/site.json` (counts per league, no events) is published; each page's
  payload is written to `dist-records/`, which is never deployed, and
  `make validate-ics` refuses a build that would publish anything else under
  `data/`. The publish guard now reads the live team calendar feeds instead
  of the team JSON files (DECISIONS 0024, ADR 0006).
- The site earns money only through Ticketmaster's own affiliate program
  while Ticketmaster is the data source; the SeatGeek and Fanatics settings
  stay empty (DECISIONS 0024).

- A team page that lists no game but links the team's official ticket page
  is indexed and in `sitemap.xml` again. #58 had made every empty page
  `noindex`, and those pages had drawn 133 of the site's 509 Search Console
  impressions in October. A league page with no game, and a team page with
  no game and no official ticket link (Rutgers), stay `noindex`. On the
  2026-10-31 live build this returns 19 team pages (13 WNBA, 6 AUSL) to the
  index. Empty pages still say no game is listed and carry no event markup.
  `validate_seo` fails if a page breaks the rule either way (DECISIONS 0020).
- A league page that lists no game but links the league's official ticket
  page is indexed and in `sitemap.xml` too (DECISIONS 0021). On the
  2026-10-31 live build that is the AUSL league page. The Big Ten league
  page, which has no league ticket link, stays `noindex` whenever it lists
  no game. An empty league page's meta description now says no games are
  listed.
- Big Ten team pages' calendar heading uses the name fans search ("Add the
  Nebraska women's basketball schedule to your calendar", not "Nebraska
  Cornhuskers Womens Basketball"). Other leagues' headings are unchanged.
- Team pages put the season right after "schedule" in the title ("Las Vegas
  Aces schedule 2026: home games and tickets"), the order fans search in, and
  the meta description opens the same way. The H1 adds "and home games" when a
  home game is listed. The opening paragraph names the season and says where
  to buy tickets only when the listed games back it, and a team with nothing
  listed now says so up front. Each team page links its league's page from
  that paragraph and under the list of the league's other teams. No URL,
  feed or structured data changed.
- When a home game is listed and the title fits, team page titles now say
  "next home game and tickets" ("New York Sirens schedule 2026-27: next home
  game and tickets"), the words Search Console showed people typing from
  2026-10-21 to 10-29. Meta descriptions name the league after the team
  ("Gotham FC (NWSL) schedule 2026"). Big Ten team pages' `<h1>` uses the
  short name ("Nebraska women's basketball 2026-27 schedule and home
  games"), and the Big Ten league page's title and `<h1>` say "Big Ten
  women's basketball". No URL, feed, data file, noindex rule or link changed.
- A league or team page whose build checked Ticketmaster and found no listed
  game is now `noindex` (and has no canonical link) and is left out of
  `sitemap.xml`, so about a quarter of the site no longer asks search engines
  to index near-identical empty pages. It still says plainly that no game is
  listed, `lastmod.json` still tracks it, and it returns to the sitemap, dated
  that day, on the first build that lists a game. A build that fetched nothing
  marks no page empty. `validate_seo` now fails if an empty page is indexable
  or a page with games is `noindex`.
- Page titles and meta descriptions now use the words a fan types and fit
  what a results page shows (at most 60 and 155 characters). A team page's
  title reads "<Team> schedule and tickets: home games <season>", and its
  description opens with the next home game's date and opponent when one is
  listed. Each claim is made only where the page backs it: "home games" only
  when a home game is listed, the season only when listed games give one, and
  a page with nothing listed is just "<Team> schedule". Big Ten teams are
  "Ohio State women's basketball" in titles and descriptions only; headings,
  addresses, feeds and data files are unchanged. `validate_seo` now fails a
  page whose title or description runs over.
- Internal links. The home page now links every team's page, grouped by
  league, so a team page is one click from the home page instead of two. Each
  team page gains a "This week" strip (this team's listed games in the window
  the week-ahead page covers, or a plain sentence that none is listed from
  one date through another, and a link to `/schedule/`; a build that fetched
  nothing makes no claim, only links) and a list of the league's other teams.
  League pages link the week-ahead page. No address, heading or data file
  changes.

### Fixed

- A women's basketball game whose opponent Ticketmaster named with another
  sport's word no longer shows that word: Texas's Nov 7 home game was
  "against Northern Colorado Bears Football" and is now against "Northern
  Colorado Bears". A listing of another sport (football, baseball,
  volleyball and so on) is left out of every page and feed and named in
  COVERAGE.txt (DECISIONS 0031).
- Doubleheaders and showcases no longer pass off the event's start as a
  team's tip-off. An event listing whose name names no single matchup keeps
  its time, now labeled "(event start; game time not listed)" on the page
  and in the calendar, and is dropped from a team that has its own listing
  for that night at that venue: Nebraska's "MarketBeat Invitational" (1:00
  PM CT, the first game's slot; Nebraska plays at 3:30) is labeled, and
  Vanderbilt's Dec 18 is listed once, by its Belmont listing, instead of
  also under the 5:00 PM doubleheader. Season-ticket, parking, suite, pass
  and package listings, and matchups that name a men's team, are left out
  of every page and feed, and named in COVERAGE.txt (DECISIONS 0026).
- Played games no longer vanish from subscribed calendars. Once Ticketmaster
  drops a game that has started, every feed keeps its published entry (same
  UID, canceled games still marked canceled) for 120 days after the start.
  A game whose start, end or status changes gets a higher SEQUENCE, and any
  change sets LAST-MODIFIED. The pages still show only listed games. A
  previous feed that existed but cannot be read now refuses the build, so
  the live feeds keep their played games until it can be read
  (DECISIONS 0027).
- 43 college games that were in the Big Ten and SEC calendars now also
  reach the 14 teams' own pages and feeds that were missing them, and Penn
  State and Oregon list their home games (0 before, 8 and 6 now).
  Ticketmaster names a school differently at each host venue ("Penn State
  Lady Lion Basketball", "Minnesota Gophers Womens Basketball", "LSU
  Women's Basketball"), and a game was filed only under the team whose
  search returned it. Every fetched event is now matched against every team
  in its league, a college side is recognized by its school, mascot and the
  words "University", "Lady", "Women's" and "Basketball" (never another
  school, a men's team or another sport), and Penn State and Oregon are also
  searched under the names their home games use (2 more requests a night).
- The Montreal Victoire's page and calendar feed list its games again. The
  live build of 2026-11-04 had 23 Victoire games in the PWHL calendar and 1
  on the team's own page, which said no home game was listed: Ticketmaster
  names the team "Montréal Victoire", and "La Victoire De Montréal" for home
  games, and the participant check turned the "é" into a space. Accents are
  now folded before matching, and the French name is a second search name.
- Calendar events no longer say "Tickets: price not available from
  Ticketmaster" (or any price): the site shows no prices, and the line on
  every event was absence printed as a value. `make validate-ics` refuses an
  event that mentions a price (DECISIONS 0013, 0024).
- A game whose Ticketmaster name is a matchup ("A vs B") is now listed for a
  team only when that team is A or B. "Valley Suns vs San Diego Clippers:
  Phoenix Mercury Night", an NBA G League game, had been the only game on
  the Phoenix Mercury page and in its calendar feed because the whole event
  name used to count. A Big Ten game named by the school's short name
  ("Nebraska Women's Basketball vs ...") is still recognized.
- The `calendar_subscribe` event now also fires for the "Add to Google
  Calendar" and Outlook buttons. They are https links to
  `calendar.google.com` and `outlook.live.com` / `outlook.office.com` whose
  `.ics` feed sits in the query string, so the old check (a `webcal:` link or
  a path ending `.ics`) never matched them. Only the Apple Calendar button and
  the direct feed link were counted.

### Added

- A build-time switch for the team-page block order, `TEAM_PAGE_NEXT_GAME_FIRST`
  in `site.py`, off as shipped: on, a team page with a next home game shows
  that game and its ticket link above the subscribe block. Off, pages are
  byte-identical to before (a golden test pins it); paid-link labels and the
  feeds are unaffected either way.
- A footer contact for removal and correction requests (roadmap decision B).
  Every page's footer says to email chelsea@chelseakr.com to ask for a game
  to be removed or to report a mistake. The address is the
  `REMOVAL_CONTACT_EMAIL` setting in `pipeline/src/wsc_pipeline/site.py`;
  set it to `None` and every page is byte-identical to before. Nothing else
  changes (feeds, data files and the sitemap are untouched). A value that is
  not a plain address stops the build. `REMOVED_EVENTS` is the switch a
  request is then honoured with.
- Atom 1.0 feeds of upcoming home games under `/feeds/` (one per league with a
  home game, plus all leagues), advertised with `<link rel="alternate">` on the
  home, league and team pages, and a `/llms.txt` describing the site, its data
  source and its update cadence. Entries are dated by the game's own start
  time, never the build's fetch time, and carry no buy links.
- The home page links the all-leagues calendar (`/ics/all.ics`, #36), which
  nothing linked to before: a webcal subscribe link and the plain address,
  with the feed's own "(time TBA)" wording for all-day entries. No new
  tracking: a click already counts as `calendar_subscribe`.
- A per-event removal switch: an event id listed in `REMOVED_EVENTS`
  (`pipeline/src/wsc_pipeline/config.py`) is left out of every page,
  calendar feed and data file even while Ticketmaster still lists it, so a
  Ticketmaster request to remove an event within 24 hours can be honoured
  with one entry and a re-run of the pages workflow. The publish guard
  reports the removal instead of refusing the build (`docs/adr/0006`).
- Affiliate links, off until the owner sets her ids (`docs/DECISIONS.md`
  0018). With her Impact tracking link set, "Buy tickets" links that already
  go to SeatGeek go through it, and team pages for 25 WNBA and NWSL teams
  get a "Team shop" link to the team's Fanatics store. Every such link is
  marked `rel="sponsored noopener"` with a visible "Paid link" label next to
  it, and the footer and privacy page say so. With no id set, the site is
  byte-for-byte unchanged; the calendar feeds never change.
- A team's URL slug, display name and search names are now separate
  settings (#24). A team that sets none of them publishes exactly what it
  always did (a build of the fixture site before and after is byte-identical,
  and a test pins every published slug and feed UID). A rename can keep the
  slug, show a new display name, and keep searching for the old name; a team
  whose URL must change serves the same feed at its former path and a notice
  page that points to the new one. See `docs/DECISIONS.md` 0017.
- Subscribable `.ics` calendar feeds per league and per team, and a static
  site with one page per league and team, built nightly from the
  Ticketmaster Discovery API (#1).
- Leagues tracked: WNBA, NWSL and PWHL (#1), AUSL (#3), and NCAA women's
  basketball, Big Ten (#4).
- Favicon, Open Graph and Twitter cards, and per-league social preview
  images (#2), and a visual identity built on the navy and gold brand (#10).
- Accessibility checks with pa11y on every page in CI (#1), run in
  parallel (#11).
- The real, fetched feeds are validated before each deploy (#13).
- A `/schedule/` page with every tracked league's listed games for the
  week ahead, day by day, linked from the home page (#35). Days are named
  by date from the build's fetch time, never "today", and the page says when
  its listings were fetched. A build that fetched nothing says so instead of
  showing an empty week; a time-TBA game shows no time; a listing with no
  parsed teams shows its own name. Filtering is by league page, and
  subscribing is from each league's page.
- Search discoverability: league and team pages titled "\<team\>
  \<season\> schedule: add to your calendar", with the season taken from
  the listed games; one-click subscribe buttons for Google Calendar, Apple
  Calendar and Outlook; the next home game on every team page; "Home" and
  "Away" labels where the listing says which; schema.org structured data
  (`SportsEvent` only for games with a known date and time, `SportsTeam`,
  `BreadcrumbList`, `WebSite`); and a sitemap whose `<lastmod>` is when each
  page's schedule last changed, never the build time. `make validate-seo`
  checks all of it before each deploy, and `make validate-fixture-site`
  runs the HTML, feed and structured-data validators on a populated site.
- Calendar feeds name themselves after the team or league, link back to
  their page, and ask apps to refresh daily. UIDs are unchanged, so
  subscribers get no duplicates.
- One calendar feed with every tracked league's games, at
  `/ics/all.ics` (#36). Each game in it is the same event, under the same
  UID, as in its league feed, so a subscriber who also has a league or team
  feed is never given a second copy of a game under another UID. No existing
  feed, URL or UID changes. `make validate-ics` checks the combined feed
  against the league feeds event by event. Nothing links to it yet.
- Google Analytics 4 on the web pages. It is not loaded under Global
  Privacy Control or Do Not Track, ad features are off, and there's a
  `/privacy/` page (#15). A remembered "Opt out of analytics" control sits
  in every footer (#20). The calendar feeds are never tracked.
- A publish guard: the nightly build reads back what the live site last
  published and refuses to publish (the last good deploy stays live) when a
  league would publish an empty calendar over a non-empty one, a league
  loses more than half of at least three upcoming games, or a team loses all
  of at least three, and names the team and games (#21). A season that
  simply ended vanishes nothing. Games with a date and no announced time,
  which the feeds carry as all-day events, are compared by their date.
  `COVERAGE.txt` lists every vanished game and says when the previous
  publish could not be read, and a refused build writes the same list to
  the job summary. The thresholds, a dated per-league override and a list
  of accepted event removals (`REMOVED_EVENTS`, which the 24-hour removal
  in #9 is to share) are in `config.py`.

### Changed

- Games with a known date and no announced start time (most of the Big Ten
  women's basketball schedule) now appear in the calendar feeds as all-day
  events on their date, with "(time TBA)" ending the title, no time shown and
  no end time. They keep the UID the timed event will have, so each becomes the
  same event with a start time when Ticketmaster lists one. How Apple, Google
  and Outlook calendars treat that change from all-day to timed is untested.
  Games with no date at all stay out of the feeds. The page no longer says
  these games are missing from the calendar feed, and the coverage report
  counts all-day and every other excluded game (#18, `docs/DECISIONS.md`
  0016).
- Timed events in the calendar feeds now have an end time, estimated from
  the sport's usual game length (basketball 2 h 30 min, soccer 2 h, ice
  hockey 2 h 30 min, softball 2 h), because Ticketmaster publishes only a
  start and some calendar apps draw an event with no end as a zero-length
  marker. Each such event says "End time estimated; not published by the
  ticket source." in its description. The lengths are defaults in
  `config.GAME_DURATIONS` and can be overridden per league (#20,
  `docs/DECISIONS.md` 0015).
- The repository is public as of 2026-09-18, and the code is licensed under
  the Elastic License 2.0. `NOTICE` lists what the license doesn't cover:
  schedule, event and price data, league and team marks, the fonts and the
  vendored standards.
- Calendar-first: no prices anywhere. Each game has one ticket link to the
  home team's official seller where it's known, otherwise to the
  Ticketmaster listing (#17).
- A ticket link that goes through an affiliate template carries
  `rel="sponsored noopener"`, so search engines can tell it is paid. No
  affiliate template is set, so no page changes today (#27).

### Fixed

- Once Ticketmaster wraps its event URLs in Impact affiliate tracking (it
  does that itself when a publisher id is on the developer account), no
  calendar feed carries one: each feed carries the address the link forwards
  to, byte for byte what it carries today, or no ticket link when there is
  none, and `make validate-ics` refuses a feed with a tracking link. On the
  pages such a link is marked "Paid link" with `rel="sponsored noopener"`,
  named by where it goes, and the footer and privacy page say so
  (`docs/DECISIONS.md` 0018, addendum).
- The `ticket_click` analytics event counts an affiliate link by where it
  goes, read from the link itself, whatever its tracking host, and reports
  that destination with `affiliate: true` instead of the tracking host. The
  "Team shop" link sends a `shop_click` event while it exists. Feeds stay
  untracked.

- The nightly site and calendar-feed rebuild failed every night from
  2026-09-20, so the published feeds stopped updating. Merging #20 reverted
  the #22 fix for an unrecognized venue time zone and left that fix's tests
  calling the feed writer without the build time. The fix is restored and
  the tests pass the build time; event UIDs and feed URLs are unchanged
  (#40).
- One event with an unrecognized venue time zone no longer stops the nightly
  build for every league (#22). The `.ics` writer now asks the same zone
  lookup the rest of the pipeline uses, so that game is written with its
  real UTC start and keeps its UID, and `COVERAGE.txt` and the run log name
  it. The venue's zone is never guessed. Games with a valid zone are
  written exactly as before.
- A canceled game was written to the calendar feeds as an ordinary
  confirmed event, so subscribers' calendars kept showing it. It now has
  `STATUS:CANCELLED` and "Canceled: " before its title; a postponed game has
  `STATUS:TENTATIVE` and "Postponed: " before its title; a rescheduled game
  says so in its description. Event UIDs and feed URLs are unchanged, so
  calendars update the events they already hold. `make validate-ics` fails
  when a feed lacks the status its page shows, including for the fixture
  site's canceled game (#19).
- Every event's `DTSTAMP` in the calendar feeds was the game's own start
  time, a date in the future for an upcoming game that moved with the game.
  It is now the time of the nightly build that wrote the feed (its fetch
  time), the same for every event and later each night. `make validate-ics`
  fails on a `DTSTAMP` after the build's fetch time. Event UIDs and feed
  URLs are unchanged (#20).
- The sitemap check in `make validate-seo` parses `sitemap.xml` with
  `defusedxml` and refuses a DTD or an entity, instead of the standard
  library parser Semgrep flags. `sitemap.py` escapes with `html.escape`,
  which gives the same output. The findings surfaced once the repository
  was public and CI could run.
- The nightly deploy stopped at `validate-html` on 2026-09-18: the new
  "Listings as of" time carried six fractional-second digits, which
  `<time datetime>` does not allow (#37). Fetch times are now also recorded
  in whole seconds, and `make validate-fixture-site` validates a populated
  build's HTML so a CI run would catch this.
- "Away at Home" listings were read with the visitor as the home team.
- A game whose home side is unknown no longer links to either team's
  seller as if it were that team's home game.

- Ticketmaster keyword-search results are checked against the event's own
  participants, so games of unrelated teams no longer appear (#7).
- Live-site defects: duplicate rows, wrong-team games, references to the
  private repository, the repository slug in page titles, and unfetched
  schedules shown as "no games" (#12).
- A title sponsor in front of a matchup ("McBride Homes Braggin' Rights:
  Illinois ... vs Missouri ...") and a game type after it ("... (Exhibition)",
  "- Game 2") are no longer welded onto a team name, and an "<event> at
  <venue>" name no longer names the venue as the home team (#23). The sponsor
  is published as an additive `event_title` and the game type as `game_type`
  (only on games that have one) and shown beside the matchup on the team
  page. A promotion in parentheses ("(Noche Latina Night)") and a ticket
  package after the away team ("Chicago Sky: Capital One Arena VIP
  Seating") are dropped from the team name, as #34 began. Measured on the
  live listings of 2026-09-20 against the previous parser: 11 of 230 games
  change on their pages and in their data (9 titles, 1 game type, 1 VIP
  package listing that now names its teams); a team's slug, feed path and
  every UID are unchanged, and a calendar event's summary still carries the
  full Ticketmaster name.
