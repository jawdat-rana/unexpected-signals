import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("newsroom_build", ROOT / "newsroom" / "build.py")
newsroom = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = newsroom  # dataclasses look the module up by name
spec.loader.exec_module(newsroom)


def test_shortcodes_render_inside_markdown():
    body = newsroom.render_body(
        "Intro *text*.\n\n"
        '{{ chart src="charts/a.js" data="data/a.csv" title="T" source="S" }}\n\n'
        '{{ datawrapper id="aBc12" title="DW" }}\n\n'
        '{{ signal value="$24M" label="given" }}\n'
    )
    assert "<em>text</em>" in body
    assert 'data-chart="charts/a.js"' in body and 'data-data="data/a.csv"' in body
    assert "datawrapper.dwcdn.net/aBc12/" in body
    assert 'class="signal-value">$24M<' in body
    assert "<p><figure" not in body and "SIGNALBLOCK" not in body


def test_unknown_shortcode_is_an_error():
    with pytest.raises(ValueError, match="unknown shortcode"):
        newsroom.render_body('{{ chrt src="a.js" }}')


def test_attribute_values_are_escaped():
    body = newsroom.render_body('{{ chart src="a.js" alt="<script>" }}')
    assert "<script>" not in body


def test_build_hides_drafts_but_lists_them(tmp_path, monkeypatch):
    stories = tmp_path / "stories"
    for slug, status, date in [("old", "published", "2026-01-01"), ("new", "draft", "2026-02-01")]:
        folder = stories / slug
        (folder / "data").mkdir(parents=True)
        (folder / "data" / "x.csv").write_text("a\n1\n")
        (folder / "post.md").write_text("private")
        (folder / "story.md").write_text(f"Body of {slug}.")
        (folder / "story.toml").write_text(
            f'title = "Title {slug}"\ndek = "Dek"\ndate = {date}\n'
            f'section = "Test"\nstatus = "{status}"\n'
        )
    monkeypatch.setattr(newsroom, "STORIES", stories)
    out = tmp_path / "_site"

    shown = newsroom.build(out)

    assert [s.slug for s in shown] == ["old"]
    assert (out / "stories/old/index.html").exists()
    assert (out / "stories/old/data/x.csv").exists()
    assert not (out / "stories/old/post.md").exists()
    assert not (out / "stories/new").exists()
    front = (out / "index.html").read_text()
    assert "In the newsroom" in front and "Title new" in front
    assert "No. 1" in (out / "stories/old/index.html").read_text()
    assert "Title new" not in (out / "feed.xml").read_text()
    assert (out / "style/index.html").exists()

    newsroom.build(out, drafts=True)
    assert (out / "stories/new/index.html").exists()


def test_new_story_copies_template(tmp_path, monkeypatch):
    monkeypatch.setattr(newsroom, "STORIES", tmp_path / "stories")
    monkeypatch.setattr(newsroom, "ROOT", tmp_path)
    import datetime as dt

    day = dt.date(2026, 11, 17)
    target = newsroom.new_story("autumn-trains", 'Is "autumn" worst?', "Trains", day)
    meta = newsroom.tomllib.loads((target / "story.toml").read_text())
    assert meta["title"] == 'Is "autumn" worst?'
    assert meta["section"] == "Trains"
    assert meta["date"] == dt.date(2026, 11, 17)
    assert meta["status"] == "draft"
    assert meta["analysis"] == "analysis/autumn-trains"
    prepare = (tmp_path / "analysis/autumn-trains/prepare.py").read_text()
    assert "stories/autumn-trains/data" in prepare
    with pytest.raises(ValueError):
        newsroom.new_story("Bad Slug", "t", "s")


def test_analytics_only_when_configured():
    assert newsroom.analytics({}) == ""
    tag = newsroom.analytics({"goatcounter": "unexpected-signals"})
    assert "unexpected-signals.goatcounter.com/count" in tag


def _story(stories, slug, date, status="ready", extra="", body="Body."):
    folder = stories / slug
    folder.mkdir(parents=True)
    (folder / "story.md").write_text(body)
    (folder / "story.toml").write_text(
        f'title = "Title {slug}"\ndek = "Dek"\ndate = {date}\n'
        f'section = "Test"\nstatus = "{status}"\n{extra}'
    )


def test_ready_stories_go_live_on_their_date(tmp_path, monkeypatch):
    import datetime as dt

    stories = tmp_path / "stories"
    _story(stories, "due", "2026-12-01")
    _story(stories, "later", "2026-12-08")
    _story(stories, "asks", "2026-12-01", extra='open = ["Check the 2024 total"]\n')
    _story(stories, "unfinished", "2026-12-01", body="About ⟨N⟩ a day.")
    _story(stories, "drafty", "2026-12-01", status="draft")
    _story(stories, "chained", "2026-12-01", extra='after = "asks"\n')
    monkeypatch.setattr(newsroom, "STORIES", stories)

    before = {s.slug: s.status for s in newsroom.load_stories(dt.date(2026, 11, 30))}
    assert before["due"] == "ready"

    on_the_day = {s.slug: s.status for s in newsroom.load_stories(dt.date(2026, 12, 1))}
    assert on_the_day == {
        "due": "published",
        "later": "ready",
        "asks": "ready",
        "unfinished": "ready",
        "drafty": "draft",
        "chained": "ready",
    }

    out = tmp_path / "_site"
    newsroom.build(out, today=dt.date(2026, 12, 1))
    assert (out / "stories/due/index.html").exists()
    assert not (out / "stories/asks").exists()
    assert "Title asks" in (out / "index.html").read_text()

    listing = newsroom.schedule(dt.date(2026, 12, 1))
    assert "open: Check the 2024 total" in listing
    assert "waits for asks to go live" in listing
    assert "unfinished text" in listing


def test_after_chains_follow_the_dates(tmp_path, monkeypatch):
    import datetime as dt

    stories = tmp_path / "stories"
    _story(stories, "first", "2026-12-03")
    _story(stories, "second", "2026-12-08", extra='after = "first"\n')
    monkeypatch.setattr(newsroom, "STORIES", stories)
    status = {s.slug: s.status for s in newsroom.load_stories(dt.date(2026, 12, 8))}
    assert status == {"first": "published", "second": "published"}


def test_updated_date_shows_in_byline_and_note(tmp_path, monkeypatch):
    import datetime as dt

    stories = tmp_path / "stories"
    _story(
        stories,
        "money",
        "2026-11-06",
        status="published",
        extra='updated = 2026-12-14\nupdate_note = "Final *2026* numbers."\n',
        body="First paragraph.",
    )
    monkeypatch.setattr(newsroom, "STORIES", stories)
    out = tmp_path / "_site"
    newsroom.build(out, today=dt.date(2026, 12, 14))
    page = (out / "stories/money/index.html").read_text()
    assert 'Updated <time datetime="2026-12-14">14 December 2026</time>' in page
    assert '<aside class="update-note"><strong>Update, 14 December 2026:</strong>' in page
    assert "<em>2026</em>" in page


def test_site_pages_build_and_are_linked(tmp_path, monkeypatch):
    import datetime as dt

    stories = tmp_path / "stories"
    _story(stories, "money", "2026-11-06", status="published", body="First paragraph.")
    monkeypatch.setattr(newsroom, "STORIES", stories)
    out = tmp_path / "_site"
    newsroom.build(out, today=dt.date(2026, 12, 14))
    page = (out / "how-this-is-made/index.html").read_text()
    assert "<h1>How this is made</h1>" in page
    assert '<meta name="description" content="Yes, this site is made with AI' in page
    story = (out / "stories/money/index.html").read_text()
    assert '<a href="../../how-this-is-made/">How this is made</a></p>' in story


def test_replays_build_on_their_own_pages(tmp_path, monkeypatch):
    import datetime as dt

    stories = tmp_path / "stories"
    _story(stories, "money", "2026-11-06", status="published")
    replays = tmp_path / "replays"
    _story(replays, "water", "2026-12-01", status="published", body="Press play.")
    _story(replays, "ships", "2026-12-01", status="draft")
    monkeypatch.setattr(newsroom, "STORIES", stories)
    monkeypatch.setattr(newsroom, "REPLAYS", replays)
    out = tmp_path / "_site"

    shown = newsroom.build(out, today=dt.date(2026, 12, 14))

    # Replays are not stories: not on the front page list or in the feed.
    assert [s.slug for s in shown] == ["money"]
    assert "water" not in (out / "feed.xml").read_text()
    page = (out / "replays/water/index.html").read_text()
    assert '<body class="replay-page">' in page
    assert "Press play." in page
    assert not (out / "replays/ships").exists()
    index = (out / "replays/index.html").read_text()
    assert 'href="../replays/water/"' in index and "ships" not in index
    story = (out / "stories/money/index.html").read_text()
    assert '<body class="">' in story and '<a href="../../replays/">Replays</a>' in story


def test_schedule_lists_replays(tmp_path, monkeypatch):
    import datetime as dt

    stories = tmp_path / "stories"
    _story(stories, "ice", "2026-12-01")
    replays = tmp_path / "replays"
    _story(replays, "water", "2026-12-21", status="draft")
    monkeypatch.setattr(newsroom, "STORIES", stories)
    monkeypatch.setattr(newsroom, "REPLAYS", replays)

    table = newsroom.schedule(dt.date(2026, 11, 28))

    lines = [line for line in table.splitlines() if line.startswith("| 2026")]
    assert lines[0].startswith("| 2026-12-01 | Title ice |")
    assert lines[1].startswith("| 2026-12-21 | Replay: Title water | draft |")


def test_previews_build_unpublished_stories_with_noindex(tmp_path, monkeypatch):
    import datetime as dt

    stories = tmp_path / "stories"
    _story(stories, "live", "2026-11-01", status="published")
    _story(stories, "soon", "2026-12-08")
    _story(stories, "drafty", "2026-12-10", status="draft")
    replays = tmp_path / "replays"
    _story(replays, "later", "2026-12-12", status="draft")
    monkeypatch.setattr(newsroom, "STORIES", stories)
    monkeypatch.setattr(newsroom, "REPLAYS", tmp_path / "no-replays")
    out = tmp_path / "preview"

    built = newsroom.build_previews(out, today=dt.date(2026, 11, 30))
    assert sorted(s.slug for s in built) == ["drafty", "soon"]
    page = (out / "soon" / "index.html").read_text()
    assert '<meta name="robots" content="noindex, nofollow">' in page
    assert not (out / "live").exists()

    # A pull request's replays get a preview with the replay look; its stories stay out.
    built = newsroom.build_previews(
        tmp_path / "pv2", stories_dir=tmp_path / "none", replays_dir=replays,
        today=dt.date(2026, 11, 30),
    )  # fmt: skip
    assert [s.slug for s in built] == ["later"]
    assert "replay-page" in (tmp_path / "pv2" / "later" / "index.html").read_text()

    other = tmp_path / "pr" / "stories"
    _story(other, "drafty", "2026-12-10", status="draft", body="Newer text.")
    _story(other, "soon", "2026-12-08", body="Old copy.")
    newsroom.build_previews(out, stories_dir=other, only={"drafty"})
    assert "Newer text." in (out / "drafty" / "index.html").read_text()
    assert "Old copy." not in (out / "soon" / "index.html").read_text()
    assert newsroom.STORIES == stories

    listing = newsroom.schedule(dt.date(2026, 11, 30))
    assert "[preview](https://jawdat-rana.github.io/unexpected-signals/preview/soon/)" in listing
    assert "[page](https://jawdat-rana.github.io/unexpected-signals/stories/live/)" in listing
