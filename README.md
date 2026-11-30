# ISO Grabber

A tiny launcher that finds and downloads **official** operating system images, with checksum verification and a download folder you choose.

- Linux, security, server/BSD distros, official Windows download pages, modified-Windows builders (Tiny11, Nano11, AtlasOS) and freely licensed retro OSes from the Internet Archive
- Icons and screenshots for each OS
- Python 3.8+ only, no extra packages

## Run it
```
python iso_grabber.py
```
Or grab `ISOGrabber.exe` from the [latest release](../../releases/latest).

## Build the exe
Double-click `build_exe.bat` (needs Python), or push a tag like `v1.0.0` and the GitHub Action builds and attaches it to a release.

## Notes
Windows ISOs come from Microsoft's own pages. Modified Windows entries link to builders that work from your own official ISO. No pirated software is fetched. Not affiliated with any listed project.
