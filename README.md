# ISO Grabber

A tiny launcher that finds and downloads **official** operating system images, with checksum verification and a download folder you choose. Windows app available now; macOS and Linux run the Python script.

- Linux, security, server/BSD distros, official Windows download pages, modified-Windows builders (Tiny11, Nano11, AtlasOS) and freely licensed retro OSes from the Internet Archive
- Icons and screenshots for each OS
- Python 3.8+ only, no extra packages
- Search box, edition/version picker (Ubuntu 26.04/24.04/22.04, Debian netinst/DVD/live, Alpine, Kali…)
- Resumable downloads with disk-space check, checksum verification and an Open folder button
- Update notice when a newer release is published
- Custom backgrounds with liquid glass, Random ISO, and a scanner for ISOs already on your PC

## Run it
```
python3 iso_grabber.py
```

## Downloads
Windows: `ISOGrabber-windows.exe` from the [latest release](../../releases/latest), or `ISOGrabber-windows.zip` (double-click `Start ISO Grabber.bat`). Linux: `ISOGrabber-linux.zip` (run `bash run.sh`). Both zips need Python 3.8+ and include the music, icon and a build script.

## Build it yourself
Windows: `build_exe.bat` - macOS/Linux: `bash build_unix.sh`. Or push a tag like `v1.0.0` and the GitHub Action builds the Windows exe.

## Notes
Windows ISOs come from Microsoft's own pages. Modified Windows entries link to builders that work from your own official ISO. No pirated software is fetched. Not affiliated with any listed project. macOS: right-click > Open the first time (unsigned).

## Background music
Put a file named `music.mp3` in the repo root: the website plays it, and the exe build bundles it automatically. The bundled track is “Foggy Day” by VirtueXII (https://pixabay.com/music/beats-foggy-day-261590/), used under the Pixabay Content License. You can also use the **Choose file** button to play your own audio locally; it is never uploaded.

## What's new in 1.1.0
- Appearance: preset backgrounds or your own image, with dim/blur and a liquid glass finish behind the icons.
- Random ISO button (respects your current search).
- Find ISOs on this PC: quick scan, full scan of all drives, or a chosen folder; show in folder, SHA-256, copy path.
- Settings (theme, Save-to folder, volume, background) are now saved in your user profile and survive restarts. Before, they reset on every launch.

## What's new in 1.0.2
- Update notice: a banner appears when a newer release exists.
- Edition and version picker on Ubuntu, Lubuntu, Xubuntu, Kubuntu, Debian, Alpine and Kali (Ubuntu 26.04 LTS added).
- Search box: just start typing, or press `/`.
- Downloads: free-space check, automatic retry and resume (also after restarting the app), checksum verification, Open folder button.
- Fixed: secondary buttons were unreadable in light mode.
