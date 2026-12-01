# ISO Grabber

A tiny launcher that finds and downloads **official** operating system images, with checksum verification and a download folder you choose. Windows app available now; macOS and Linux run the Python script.

- Linux, security, server/BSD distros, official Windows download pages, modified-Windows builders (Tiny11, Nano11, AtlasOS) and freely licensed retro OSes from the Internet Archive
- Icons and screenshots for each OS
- Python 3.8+ only, no extra packages

## Run it
```
python3 iso_grabber.py
```

## Downloads
Windows: grab `ISOGrabber-windows.exe` from the [latest release](../../releases/latest). macOS and Linux builds are planned; for now run `python3 iso_grabber.py`.

## Build it yourself
Windows: `build_exe.bat` - macOS/Linux: `bash build_unix.sh`. Or push a tag like `v1.0.0` and the GitHub Action builds the Windows exe.

## Notes
Windows ISOs come from Microsoft's own pages. Modified Windows entries link to builders that work from your own official ISO. No pirated software is fetched. Not affiliated with any listed project. macOS: right-click > Open the first time (unsigned).

## Background music
Put a file named `music.mp3` in the repo root: the website plays it, and the exe build bundles it automatically. The bundled track is “Foggy Day” by VirtueXII (https://pixabay.com/music/beats-foggy-day-261590/), used under the Pixabay Content License. You can also use the **Choose file** button to play your own audio locally; it is never uploaded.
