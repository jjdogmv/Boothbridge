# Incremental rekordbox XML workflow

1. Export the entire Traktor collection to rekordbox XML with Preserve individual file paths enabled and Copy audio disabled. Back up rekordbox and import this initial snapshot. Verify the result in rekordbox before treating it as the baseline.
2. Keep the successfully imported complete XML unchanged, in a separate folder. Do not use a native rekordbox export as the baseline: its analysis and metadata representations differ.
3. For each later sync, export the complete collection again, with identical options and source scope. Use Tools > Compare rekordbox XML exports, choose the previous confirmed XML, the new complete XML and an output folder.
4. The tool writes a fresh subfolder with rekordbox-delta.xml (new and changed tracks only, no partial playlists) and sync-report.json. Identity is the normalized file path, not TrackID or AUDIO_ID. All track metadata including play count, cues and tempo markers are compared. Playlist order and membership are compared using file paths. Renames/moves are reported as removal plus addition.
5. In rekordbox import the delta collection tracks, accepting updates only after checking the preview. For new/changed playlists use the full current XML and verify existing playlist replacement behavior in your version of rekordbox. Review removals manually; nothing is deleted. Save the new full XML as baseline only after verifying the updates. Do not import an empty delta.
   
This is a non-destructive comparison and delta generator, not direct database synchronization. XML import behavior and retention of analysis must be verified in rekordbox. Use full snapshots with the same scope/options; comparison cannot prove that they were imported or came from the same source. Duplicate paths/IDs or ambiguous playlist paths are refused. No personal collection is part of the repository.

## Initial import acceptance check

- Back up the existing rekordbox library first; keep the original collection and audio untouched.
- Disable automatic BPM/grid analysis for existing analysed tracks before testing XML updates, if the installed version allows it. Do not select re-analysis of the entire collection.
- Import a few representative tracks from the XML browser: a previously missing cue, a loop, and two files with the same audio fingerprint but different paths. Check the actual pad assignments, colours, cue positions and loop duration.
- Import the complete collection and playlist tree only after the sample succeeds. Check empty playlists, nested folders, order, and existing playlists. Export a fresh native rekordbox XML for an independent comparison by path. Track IDs can differ; native BPM/grid data may also contain additional analysis.
- Do not use the generated complete snapshot as the next baseline until the import has been verified. A generated XML is not proof of an applied update.
