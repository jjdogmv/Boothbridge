# Synthetic regression tests, no personal collection data.
import xml.etree.ElementTree as ET

from djapp.export import nml as writer, rbxml
from djapp.model import GRID, Track
from djapp.sources.nml import read_entry


def test_assigned_grid_and_load_are_hotcues():
    source = ET.fromstring("""
    <ENTRY TITLE="Synthetic">
      <LOCATION VOLUME="D:" DIR="/:Music/:" FILE="example.mp3"/>
      <TEMPO BPM="124"/>
      <CUE_V2 NAME="AutoGrid" TYPE="4" START="240" LEN="0" HOTCUE="0"/>
      <CUE_V2 NAME="Load" TYPE="3" START="240" LEN="0" HOTCUE="6"/>
      <CUE_V2 NAME="Start" TYPE="0" START="30000" LEN="0" HOTCUE="1"/>
      <CUE_V2 NAME="End" TYPE="0" START="180000" LEN="0" HOTCUE="3"/>
      <CUE_V2 NAME="Loop" TYPE="5" START="50000" LEN="2000" HOTCUE="5"/>
      <CUE_V2 NAME="Grid only" TYPE="4" START="90000" LEN="0" HOTCUE="-1"/>
    </ENTRY>
    """)
    track = read_entry(source)
    result = rbxml.track_el(track, 1, track.path)
    assert result.find("TEMPO").get("Inizio") == "0.240000"
    marks = {int(m.get("Num")): m for m in result.findall("POSITION_MARK")}
    assert set(marks) == {0, 1, 3, 5, 6}
    assert [marks[i].get("Type") for i in (0, 1, 3, 5, 6)] == ["0", "0", "0", "4", "0"]
    assert marks[0].get("Start") == marks[6].get("Start") == "0.240000"
    assert marks[5].get("End") == "52.000000"
    for slot, rgb in {0: (225,225,225), 1: (85,180,211), 3: (85,180,211),
                      5: (54,182,91), 6: (239,192,0)}.items():
        assert tuple(int(marks[slot].get(k)) for k in ("Red","Green","Blue")) == rgb
    back = writer.entry(track, track.path)
    assert len([m for m in back.findall("CUE_V2") if m.get("TYPE") == "4"]) == 1
    assert next(c for c in read_entry(back).cues if c.kind == GRID).hotcue == 0


def test_grid_does_not_replace_an_ordinary_cue_on_same_pad():
    track = read_entry(ET.fromstring("""
    <ENTRY><CUE_V2 TYPE="4" START="240" HOTCUE="0"/>
    <CUE_V2 TYPE="0" START="500" HOTCUE="0" COLOR="#123456"/></ENTRY>
    """))
    assert track.grid == 240
    assert len(track.cues) == 1
    assert track.cues[0].color == "#123456"
    assert track.cues[0].start == 500


def test_unassigned_grid_does_not_invent_pad():
    track = Track(path="D:/Music/example.mp3", grid=240)
    out = writer.entry(track, track.path)
    assert out.find("CUE_V2").get("HOTCUE") == "-1"
    assert not read_entry(out).cues
