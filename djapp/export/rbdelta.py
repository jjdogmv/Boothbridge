# Boothbridge
# Incremental rekordbox XML comparison. Never edits the destination database.
from __future__ import annotations

import json
import ntpath
import os
import re
import tempfile
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path

import defusedxml.ElementTree as SafeET

from .. import APP_NAME
from ..sources import check_size, MAX_TRACKS, MAX_CUES, MAX_NODES, MAX_REFS
from ..sources.rbxml import url_to_path
from .common import write_xml
from .files import Cancelled


def identity(location: str) -> str:
    p = url_to_path(location)
    if not p:
        raise ValueError("A track has no file location.")
    if re.match(r"^[A-Za-z]:[/\\\\]", p) or p.startswith(("//", "\\\\")):
        return ntpath.normcase(ntpath.normpath(p))
    return os.path.normpath(p)


def fingerprint(track):
    # IDs are allocated afresh for every XML export. Compare actual content.
    attrs = tuple(sorted((k, v) for k, v in track.attrib.items()
                         if k not in ("TrackID", "Location")))
    tempo = tuple(tuple(sorted(c.attrib.items())) for c in track.findall("TEMPO"))
    marks = tuple(sorted(tuple(sorted(c.attrib.items())) for c in track.findall("POSITION_MARK")))
    other = tuple(ET.tostring(c, encoding="unicode").strip()
                  for c in track if c.tag not in ("TEMPO", "POSITION_MARK"))
    return attrs, tempo, marks, other


def read_snapshot(path, cancel=None):
    check_size(str(path))
    root = SafeET.parse(path).getroot()
    product = root.find("PRODUCT")
    if (root.tag != "DJ_PLAYLISTS" or product is None
            or product.get("Name") != APP_NAME):
        raise ValueError("Choose complete Boothbridge rekordbox XML exports, not a native rekordbox export.")
    col = root.find("COLLECTION")
    top = root.find("PLAYLISTS/NODE")
    if col is None or top is None or top.get("Type") != "0":
        raise ValueError("Missing collection or playlist root.")
    tracks, ids, lists, tree = {}, {}, {}, []
    marks = refs = 0

    def stop():
        if cancel is not None and cancel.is_set():
            raise Cancelled()

    for t in col.findall("TRACK"):
        stop()
        key, tid = identity(t.get("Location", "")), t.get("TrackID")
        if not tid or tid in ids or key in tracks:
            raise ValueError("Duplicate TrackID or file path; export with Preserve individual file paths.")
        tracks[key], ids[tid] = t, key
        marks += len(t.findall("POSITION_MARK")) + len(t.findall("TEMPO"))
        if len(tracks) > MAX_TRACKS or marks > MAX_CUES:
            raise ValueError("Collection exceeds safety limits.")
    if int(col.get("Entries", "-1")) != len(tracks):
        raise ValueError("Incorrect collection entry count.")

    seen = set()

    def walk(node, parent=(), depth=0):
        nonlocal refs
        stop()
        if depth > 100 or len(tree) >= MAX_NODES:
            raise ValueError("Playlist tree exceeds safety limits.")
        key = parent + (node.get("Name", ""),)
        kind = node.get("Type")
        if key in seen:
            raise ValueError("Ambiguous duplicate playlist or folder name: " + " / ".join(key))
        seen.add(key)
        tree.append((key, kind))
        if kind == "0":
            for child in node.findall("NODE"):
                walk(child, key, depth+1)
        elif kind == "1":
            if node.get("KeyType") != "0":
                raise ValueError("Only TrackID-based playlists are supported.")
            keys = [t.get("Key") for t in node.findall("TRACK")]
            refs += len(keys)
            if refs > MAX_REFS or any(k not in ids for k in keys):
                raise ValueError("Invalid playlist references.")
            if int(node.get("Entries", "-1")) != len(keys):
                raise ValueError("Incorrect playlist entry count.")
            lists[key] = tuple(ids[k] for k in keys)
        else:
            raise ValueError("Unknown playlist node type.")

    for n in top.findall("NODE"):
        walk(n)
    return root, tracks, lists, tree


def generate(previous, current, out, progress=None, cancel=None):
    say = progress or (lambda pct, msg: None)
    say(5, "Reading previous XML...")
    _, old, old_lists, old_tree = read_snapshot(previous, cancel)
    say(35, "Reading current XML...")
    root, new, new_lists, new_tree = read_snapshot(current, cancel)
    say(65, "Comparing tracks and playlists...")
    added = [k for k in new if k not in old]
    removed = [k for k in old if k not in new]
    changed = []
    for k in new:
        if cancel is not None and cancel.is_set():
            raise Cancelled()
        if k in old and fingerprint(old[k]) != fingerprint(new[k]):
            changed.append(k)
    added_lists = [k for k in new_lists if k not in old_lists]
    removed_lists = [k for k in old_lists if k not in new_lists]
    changed_lists = [k for k in new_lists if k in old_lists and new_lists[k] != old_lists[k]]
    report = {
        "previous": str(previous), "current": str(current),
        "previous_tracks": len(old), "current_tracks": len(new),
        "new_tracks": added, "changed_tracks": changed, "removed_tracks": removed,
        "new_playlists": added_lists, "changed_playlists": changed_lists,
        "removed_playlists": removed_lists, "tree_changed": old_tree != new_tree,
        "notice": "No database or audio files were changed. Import new/changed tracks from delta XML. Use the complete current XML for playlist updates; removals require manual review.",
    }
    wanted = set(added + changed)
    if cancel is not None and cancel.is_set():
        raise Cancelled()
    dest = Path(tempfile.mkdtemp(prefix="rekordbox-sync-", dir=out))
    delta = ET.Element("DJ_PLAYLISTS", dict(root.attrib))
    delta.append(deepcopy(root.find("PRODUCT")))
    col = ET.SubElement(delta, "COLLECTION", Entries=str(len(wanted)))
    for k, track in new.items():
        if k in wanted:
            col.append(deepcopy(track))
    pls = ET.SubElement(delta, "PLAYLISTS")
    ET.SubElement(pls, "NODE", Type="0", Name="ROOT", Count="0")
    # No partial playlists: their import could replace a complete list.
    write_xml(delta, str(dest / "rekordbox-delta.xml"), '<?xml version="1.0" encoding="UTF-8"?>')
    (dest / "sync-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    say(100, "Comparison complete")
    return report, str(dest)
