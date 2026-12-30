# Synthetic regression tests; never use a real music collection.
import xml.etree.ElementTree as ET

import pytest

from djapp import export
from djapp.export import rbxml
from djapp.model import Cue, Node, Track, track_path_identity, unique_tracks


def library(tmp_path):
    a = tmp_path / "a" / "same.mp3"
    b = tmp_path / "b" / "same.mp3"
    for path, data in ((a, b"first file"), (b, b"second file")):
        path.parent.mkdir()
        path.write_bytes(data)
    first = Track(title="First", path=str(a), audio_id="same-fingerprint",
                  bpm=123, duration=100, cues=[Cue(start=1000, hotcue=1)])
    second = Track(title="Second", path=str(b), audio_id="same-fingerprint",
                   bpm=125, duration=110, cues=[Cue(start=2000, hotcue=1)])
    return [Node("folder", "Sets", children=[
        Node("playlist", "Ordered", tracks=[second, first, second]),
        Node("smartlist", "Smart", tracks=[first, second]),
    ])], first, second


@pytest.mark.parametrize("copy", [False, True])
def test_export_by_path(tmp_path, copy):
    nodes, first, second = library(tmp_path)
    assert len(unique_tracks(nodes)) == 1
    assert len(unique_tracks(nodes, track_path_identity)) == 2
    dest = tmp_path / "out"
    rep = export.run("Rekordbox XML", nodes, str(dest), {
        "copy_music": copy, "verify_copy": False, "rb_preserve_paths": True,
    })
    root = ET.parse(rep.path).getroot()
    tracks = root.findall("COLLECTION/TRACK")
    assert rep.tracks == len(tracks) == 2
    assert [t.get("Name") for t in tracks] == ["Second", "First"]
    assert [t.find("POSITION_MARK").get("Start") for t in tracks] == ["2.000000", "1.000000"]
    assert [float(t.get("AverageBpm")) for t in tracks] == [125, 123]
    assert len({t.get("Location") for t in tracks}) == 2
    if copy:
        assert sorted(p.read_bytes() for p in (dest / "Contents").rglob("*.mp3")) == [
            b"first file", b"second file"]
    else:
        assert [t.get("Location") for t in tracks] == [rbxml.location(second.path), rbxml.location(first.path)]
    lists = root.findall("PLAYLISTS/NODE/NODE/NODE")
    assert [[t.get("Key") for t in p.findall("TRACK")] for p in lists] == [
        ["1", "2", "1"], ["2", "1"]]
    assert first.audio_id == second.audio_id == "same-fingerprint"


def test_original_mode_unchanged(tmp_path):
    nodes, first, second = library(tmp_path)
    rep = rbxml.export(nodes, str(tmp_path / "original"))
    root = ET.parse(rep.path).getroot()
    assert rep.tracks == 1
    assert len(root.findall("COLLECTION/TRACK")) == 1
    assert [t.get("Key") for t in root.findall("PLAYLISTS/NODE/NODE/NODE/TRACK")] == ["1"] * 5


def test_same_path_remains_one_track(tmp_path):
    nodes, first, second = library(tmp_path)
    alias = Track(path=str(tmp_path / "a" / ".." / "a" / "same.mp3"), audio_id="another")
    nodes[0].children[0].tracks.append(alias)
    assert len(unique_tracks(nodes, track_path_identity)) == 2
