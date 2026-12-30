# Synthetic regression: empty playlists are part of the Traktor folder hierarchy.
import xml.etree.ElementTree as ET

from djapp import export
from djapp.model import playlists
from djapp.sources import nml


def test_empty_playlists_survive_nml_to_rbxml(tmp_path):
    source = tmp_path / "collection.nml"
    source.write_text("""<?xml version="1.0" encoding="UTF-8"?>
<NML VERSION="19">
  <COLLECTION ENTRIES="1">
    <ENTRY TITLE="One">
      <LOCATION VOLUME="D:" DIR="/:Music/:" FILE="one.mp3"/>
      <TEMPO BPM="124"/>
    </ENTRY>
  </COLLECTION>
  <PLAYLISTS><NODE TYPE="FOLDER" NAME="$ROOT"><SUBNODES COUNT="2">
    <NODE TYPE="PLAYLIST" NAME="Empty root"><PLAYLIST ENTRIES="0" TYPE="LIST" UUID="e1"/></NODE>
    <NODE TYPE="FOLDER" NAME="Sets"><SUBNODES COUNT="3">
      <NODE TYPE="PLAYLIST" NAME="First"><PLAYLIST ENTRIES="1" TYPE="LIST" UUID="p">
        <ENTRY><PRIMARYKEY TYPE="TRACK" KEY="D:/:Music/:one.mp3"/></ENTRY>
      </PLAYLIST></NODE>
      <NODE TYPE="PLAYLIST" NAME="Empty nested"><PLAYLIST ENTRIES="0" TYPE="LIST" UUID="e2"/></NODE>
      <NODE TYPE="FOLDER" NAME="More"><SUBNODES COUNT="1">
        <NODE TYPE="PLAYLIST" NAME="Empty deep"><PLAYLIST ENTRIES="0" TYPE="LIST" UUID="e3"/></NODE>
      </SUBNODES></NODE>
    </SUBNODES></NODE>
  </SUBNODES></NODE></PLAYLISTS>
</NML>""", encoding="utf-8")
    nodes = nml.load(str(source))
    lists = list(playlists(nodes))
    assert [(p.name, len(p.tracks)) for p in lists[:4]] == [
        ("Empty root", 0), ("First", 1), ("Empty nested", 0), ("Empty deep", 0)]
    assert [lists[i].uuid for i in (0, 2, 3)] == ["e1", "e2", "e3"]
    rep = export.run("Rekordbox XML", nodes, str(tmp_path / "out"), {
        "copy_music": False, "verify_copy": False, "rb_preserve_paths": True,
    })
    root = ET.parse(rep.path).getroot().find("PLAYLISTS/NODE")
    assert [n.get("Name") for n in root.findall("NODE")][:2] == ["Empty root", "Sets"]
    sets = root.find("NODE[@Name='Sets']")
    assert [n.get("Name") for n in sets.findall("NODE")] == ["First", "Empty nested", "More"]
    for path in ("NODE[@Name='Empty root']",
                 "NODE[@Name='Sets']/NODE[@Name='Empty nested']",
                 "NODE[@Name='Sets']/NODE[@Name='More']/NODE[@Name='Empty deep']"):
        p = root.find(path)
        assert p is not None
        assert p.get("Type") == "1"
        assert p.get("Entries") == "0"
        assert not p.findall("TRACK")
    assert sets.find("NODE[@Name='First']").get("Entries") == "1"
