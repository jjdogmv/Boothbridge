# Experimental Windows builds

This fork uses the upstream Windows packaging scripts. The CI workflow first builds the native C++ core, runs selected regression tests, then builds the portable ZIP with the upstream build.py.

The artifact is experimental, unsigned, and is not an official upstream release. Download the artifact from a successful Actions run, extract the inner portable ZIP in a separate folder, and launch Boothbridge.exe from that folder. Keep the runtime folder and portable.flag alongside the executable.

The original noncommercial license and attribution apply. Do not upload personal music, collection files, or credentials to this public repository.

The workflow runs on pushes to feature/*, fix/* and main once this file is present on the corresponding branch. Fork Actions may need to be enabled by the owner. The first run validates the toolchain; a successful CI build does not replace testing in rekordbox or on a player.
