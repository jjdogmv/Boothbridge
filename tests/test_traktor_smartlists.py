# Regression tests for resolving simple Traktor smartlists without rewriting the NML.
from djapp.model import Node, Track
from djapp.sources.nml import resolve_smartlists


def test_smartlist_path_comment_and_order():
    first = Track(path="E:/relocated/a.mp3", comment="Closing track")
    second = Track(path="E:/relocated/b.mp3", comment="Other")
    third = Track(path="E:/relocated/c.mp3", comment="CLOSING")
    tracks = {
        "D:/:Music/:House/:a.mp3": first,
        "D:/:Music/:House/:b.mp3": second,
        "D:/:Music/:Techno/:c.mp3": third,
    }
    path = Node("smartlist", "House", query=r'$FILEPATH % "d:\music\house"')
    comment = Node("smartlist", "Closing", query='$COMMENT % "closing"')
    ordinary = Node("playlist", "Manual", tracks=[third, first])
    folder = Node("folder", "Sets", children=[path, comment, ordinary])
    resolve_smartlists([folder], tracks)
    assert path.tracks == [first, second]
    assert comment.tracks == [first, third]
    assert ordinary.tracks == [third, first]
    assert path.kind == "smartlist"
    assert path.query == r'$FILEPATH % "d:\music\house"'


def test_unsupported_and_no_matches(caplog):
    track = Track(comment="Closing")
    unsupported = Node("smartlist", "Complex", query='$COMMENT % "closing" AND $BPM > 120')
    empty = Node("smartlist", "Empty", query='$COMMENT % "missing"')
    resolve_smartlists([unsupported, empty], {"D:/:Music/:a.mp3": track})
    assert not unsupported.tracks
    assert not empty.tracks
    assert "Unsupported Traktor smartlist expression" in caplog.text
