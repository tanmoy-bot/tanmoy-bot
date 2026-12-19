import datetime as dt
import xml.dom.minidom

import showcase


def iso(delta):
    return (dt.datetime.now(dt.timezone.utc) - delta).strftime("%Y-%m-%dT%H:%M:%SZ")


def test_ago_units():
    assert showcase.ago(iso(dt.timedelta(days=3))) == "3d ago"
    assert showcase.ago(iso(dt.timedelta(hours=5))) == "5h ago"
    assert showcase.ago(iso(dt.timedelta(minutes=12))) == "12m ago"
    assert showcase.ago(iso(dt.timedelta(seconds=5))) == "just now"


def test_showcase_svg_is_valid_xml_and_lists_every_project():
    svg = showcase.showcase_svg("tester")
    xml.dom.minidom.parseString(svg)
    for name, *_ in showcase.PROJECTS:
        assert name in svg


def test_activity_svg_handles_no_rows():
    svg = showcase.activity_svg("tester", [])
    xml.dom.minidom.parseString(svg)
    assert "No recent public pushes" in svg


def test_activity_svg_escapes_and_truncates():
    row = ("repo", "<b>" + "x" * 80, iso(dt.timedelta(hours=1)))
    svg = showcase.activity_svg("tester", [row])
    xml.dom.minidom.parseString(svg)
    assert "&lt;b&gt;" in svg
