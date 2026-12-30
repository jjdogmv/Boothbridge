# Synthetic tests for incremental exports.
import json
import xml.etree.ElementTree as ET

import pytest

from djapp.export import rbdelta


def snapshot(path, rows, order):
    root = ET.Element("DJ_PLAYLISTS", Version="1.0.0")
    ET.SubElement(root, "PRODUCT", Name="Boothbridge")
    col = ET.SubElement(root, "COLLECTION", Entries=str(len(rows)))
    for tid, loc, cue in rows:
        t = ET.SubElement(col, "TRACK", TrackID=str(tid), Location=loc, Name="Track")
        ET.SubElement(t, "POSITION_MARK", Num="0", Start=str(cue))
    top = ET.SubElement(ET.SubElement(root, "PLAYLISTS"), "NODE", Name="ROOT", Type="0", Count="1")
    p = ET.SubElement(top, "NODE", Type="1", Name="Set", KeyType="0", Entries=str(len(order)))
    for tid in order:
        ET.SubElement(p, "TRACK", Key=str(tid))
    ET.ElementTree(root).write(path, encoding="utf-8")


def test_delta(tmp_path):
    a, b = tmp_path / "old.xml", tmp_path / "new.xml"
    snapshot(a, [(1, "file://localhost/D:/Music/A%23.mp3", 1),
                 (2, "file://localhost/D:/Music/B.mp3", 2),
                 (3, "file://localhost/D:/Music/C.mp3", 3)], [1, 2, 3])
    snapshot(b, [(9, "file://localhost/d:/music/a%23.mp3", 1),
                 (8, "file://localhost/D:/Music/B.mp3", 5),
                 (7, "file://localhost/D:/Music/D.mp3", 4)], [7, 9, 8])
    original = b.read_bytes()
    report, folder = rbdelta.generate(a, b, tmp_path)
    assert len(report["new_tracks"]) == len(report["changed_tracks"]) == len(report["removed_tracks"]) == 1
    assert report["changed_playlists"] == [("Set",)]
    assert not report["tree_changed"]
    from pathlib import Path
    dest = Path(folder)
    root = ET.parse(dest / "rekordbox-delta.xml").getroot()
    assert [t.get("TrackID") for t in root.findall("COLLECTION/TRACK")] == ["8", "7"]
    assert root.find("PLAYLISTS/NODE").get("Count") == "0"
    assert len(json.loads((dest / "sync-report.json").read_text())["removed_tracks"]) == 1
    assert b.read_bytes() == original
    report, other = rbdelta.generate(b, b, tmp_path)
    assert other != folder
    assert not report["new_tracks"] and not report["changed_tracks"] and not report["removed_tracks"]
    assert not report["changed_playlists"]


def test_reject_duplicate_paths(tmp_path):
    a = tmp_path / "bad.xml"
    snapshot(a, [(1, "file://localhost/D:/Music/A.mp3", 1),
                 (2, "file://localhost/d:/music/a.mp3", 2)], [1, 2])
    with pytest.raises(ValueError, match="Duplicate"):
        rbdelta.generate(a, a, tmp_path)
