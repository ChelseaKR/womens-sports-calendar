"""/contact/ and /support/ send visitors to /about/ (DECISIONS 0049).

GitHub Pages cannot answer with a real redirect, so each address is a small
notice page: a plain link to /about/, a meta refresh to it, noindex, and no
entry in the sitemap, like the notice page at a team's former slug
(site.render_moved_team, DECISIONS 0033).
"""

from __future__ import annotations

import importlib.util
import re
import shutil
from datetime import UTC, datetime
from pathlib import Path

import pytest

from wsc_pipeline import indexnow, site, validate_seo
from wsc_pipeline.site_data import records_dir

from .fixture_site import BASE_URL, build_fixture_site

PIPELINE = Path(__file__).resolve().parents[1]
PATHS = ("/contact/", "/support/")


@pytest.fixture(scope="module")
def dist(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("redirects") / "dist"
    build_fixture_site(out, now=datetime(2026, 9, 18, 8, 30, tzinfo=UTC))
    return out


def _copy(dist: Path, tmp_path: Path) -> Path:
    """The built site and its page records (site_data.records_dir), which
    the SEO validator reads, copied so a control can break them."""
    out = tmp_path / "dist"
    shutil.copytree(dist, out)
    shutil.copytree(records_dir(dist), records_dir(out))
    return out


def _page(dist: Path, path: str) -> str:
    return (dist / path.strip("/") / "index.html").read_text(encoding="utf-8")


def test_the_two_addresses_point_at_the_about_page() -> None:
    assert {path: target for path, (_label, target) in site.REDIRECT_PAGES.items()} == {
        "/contact/": "/about/",
        "/support/": "/about/",
    }


@pytest.mark.parametrize("path", PATHS)
def test_the_build_writes_a_noindex_page_that_sends_the_visitor_to_about(dist: Path, path: str) -> None:
    html = _page(dist, path)
    head = html.split("</head>", 1)[0]
    assert '<meta name="robots" content="noindex">' in head
    assert head.count('http-equiv="refresh"') == 1
    assert '<meta http-equiv="refresh" content="0; url=/about/">' in head
    # A noindex page claims no canonical (site._base), as the former-slug notice does not.
    assert 'rel="canonical"' not in html
    main = html.split('<main id="main">', 1)[1].split("</main>", 1)[0]
    assert main.count("<h1>") == 1
    assert '<a href="/about/">About page</a>' in main
    assert "<title>" + path.strip("/").capitalize() + " | Next Home Game</title>" in head


def test_neither_address_is_in_the_sitemap_or_announced(dist: Path) -> None:
    sitemap = (dist / "sitemap.xml").read_text(encoding="utf-8")
    assert f"<loc>{BASE_URL}/about/</loc>" in sitemap
    for path in PATHS:
        assert f"<loc>{BASE_URL}{path}</loc>" not in sitemap
        assert indexnow.is_noindex(_page(dist, path))
    assert not re.search(r"/(contact|support)/", (dist / "llms.txt").read_text(encoding="utf-8"))


def test_the_seo_validator_accepts_the_built_site(dist: Path) -> None:
    pages, _events = validate_seo.validate_dist(dist)
    assert pages > 40


def test_control_a_redirect_page_that_is_not_noindex_fails_the_seo_validator(dist: Path, tmp_path: Path) -> None:
    out = _copy(dist, tmp_path)
    page = out / "contact" / "index.html"
    html = page.read_text(encoding="utf-8")
    stripped = html.replace('<meta name="robots" content="noindex">\n', "")
    assert stripped != html
    page.write_text(stripped, encoding="utf-8")
    with pytest.raises(validate_seo.SeoError, match="must be noindex"):
        validate_seo.validate_dist(out)


def test_control_a_sitemap_that_lists_a_redirect_page_fails_the_seo_validator(dist: Path, tmp_path: Path) -> None:
    out = _copy(dist, tmp_path)
    sitemap = out / "sitemap.xml"
    xml = sitemap.read_text(encoding="utf-8")
    listed = xml.replace("</urlset>", f"<url><loc>{BASE_URL}/support/</loc></url>\n</urlset>")
    assert listed != xml
    sitemap.write_text(listed, encoding="utf-8")
    with pytest.raises(validate_seo.SeoError, match="listed, not built"):
        validate_seo.validate_dist(out)


def test_the_a11y_gate_must_see_each_redirect_page_without_its_refresh() -> None:
    spec = importlib.util.spec_from_file_location(
        "check_a11y_coverage", PIPELINE / "scripts" / "check_a11y_coverage.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    expected = module.expected_paths()
    assert {"_a11y-fixtures/redirect-contact.html", "_a11y-fixtures/redirect-support.html"} <= expected
    # The pages themselves are left out of pa11y's list (Makefile `a11y` skips a meta refresh).
    assert "contact/index.html" not in expected and "support/index.html" not in expected
