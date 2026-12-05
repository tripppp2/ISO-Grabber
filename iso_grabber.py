#!/usr/bin/env python3
"""ISO Grabber v1.1.0 - run: python iso_grabber.py  (Python 3.8+, no packages needed)
Opens a local launcher in your browser. Icons/screenshots load live from
Simple Icons and Wikipedia; downloads come from official mirrors or Internet Archive."""
import hashlib, http.client, json, os, re, shutil, subprocess, sys, threading, time, uuid, webbrowser
import urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "1.1.0"
REPO = "tripppp2/ISO-Grabber"  # used by the update notice
UA = {"User-Agent": f"iso-grabber/{VERSION}"}
IA = "https://archive.org"


def E(id, cat, name, icon, wiki, desc, **k):
    return dict(id=id, cat=cat, name=name, icon=icon, wiki=wiki, desc=desc,
                type=k.pop("type", "dir"), **k)


CATALOG = [
    E("arch", "Linux", "Arch Linux", "archlinux", "Arch_Linux", "Rolling release, built your way.",
      url="https://geo.mirror.pkgbuild.com/iso/latest/", rx=r"archlinux-x86_64\.iso", sums="sha256sums.txt"),
    E("debian", "Linux", "Debian", "debian", "Debian", "The universal operating system (netinst).",
      url="https://cdimage.debian.org/debian-cd/current/amd64/iso-cd/",
      rx=r"debian-[\d.]+-amd64-netinst\.iso", sums="SHA256SUMS"),
    E("ubuntu", "Linux", "Ubuntu 24.04 LTS", "ubuntu", "Ubuntu_(operating_system)", "Friendly desktop Linux.",
      url="https://releases.ubuntu.com/24.04/", rx=r"ubuntu-24\.04[\d.]*-desktop-amd64\.iso", sums="SHA256SUMS"),
    E("mint", "Linux", "Linux Mint", "linuxmint", "Linux_Mint", "Easy, Windows-like Linux.",
      type="page", url="https://linuxmint.com/download.php"),
    E("fedora", "Linux", "Fedora", "fedora", "Fedora_Linux", "Cutting-edge, sponsored by Red Hat.",
      type="page", url="https://fedoraproject.org/workstation/download"),
    E("kali", "Security", "Kali Linux", "kalilinux", "Kali_Linux", "Penetration-testing and security toolkit (installer ISO).",
      url="https://cdimage.kali.org/current/", rx=r"kali-linux-[\d.]+-installer-amd64\.iso", sums="SHA256SUMS"),
    E("parrot", "Security", "Parrot OS", "parrotsecurity", "Parrot_OS", "Security, privacy and development distro.",
      type="page", url="https://parrotsec.org/download/"),
    E("tails", "Security", "Tails", "tails", "Tails_(operating_system)", "Privacy-first live system that routes everything through Tor.",
      type="page", url="https://tails.net/install/"),
    E("lubuntu", "Linux", "Lubuntu 24.04", None, "Lubuntu", "Lightweight Ubuntu with LXQt, great for older PCs.",
      url="https://cdimage.ubuntu.com/lubuntu/releases/24.04/release/", rx=r"lubuntu-24\.04[\d.]*-desktop-amd64\.iso", sums="SHA256SUMS"),
    E("xubuntu", "Linux", "Xubuntu 24.04", None, "Xubuntu", "Ubuntu with the light, tidy Xfce desktop.",
      url="https://cdimage.ubuntu.com/xubuntu/releases/24.04/release/", rx=r"xubuntu-24\.04[\d.]*-desktop-amd64\.iso", sums="SHA256SUMS"),
    E("kubuntu", "Linux", "Kubuntu 24.04", None, "Kubuntu", "Ubuntu with the polished KDE Plasma desktop.",
      url="https://cdimage.ubuntu.com/kubuntu/releases/24.04/release/", rx=r"kubuntu-24\.04[\d.]*-desktop-amd64\.iso", sums="SHA256SUMS"),
    E("nyarch", "Linux", "Nyarch Linux", None, "Nyarch_Linux", "Anime-themed Arch-based GNOME desktop with a built-in assistant.",
      type="page", url="https://nyarchlinux.moe"),
    E("amogos", "Linux", "AmogOS", None, "AmogOS", "Among Us parody distro, lightweight (Openbox/LXDE). A joke OS: try it in a VM.",
      type="page", url="https://amog-os.github.io/install.html"),
    E("pop", "Linux", "Pop!_OS", "popos", "Pop!_OS", "System76's polished, developer-friendly distro.",
      type="page", url="https://system76.com/pop/download"),
    E("endeavour", "Linux", "EndeavourOS", "endeavouros", "EndeavourOS", "Friendly, near-vanilla Arch with an installer.",
      type="page", url="https://endeavouros.com"),
    E("manjaro", "Linux", "Manjaro", "manjaro", "Manjaro", "Arch-based, beginner-friendly, rolling.",
      type="page", url="https://manjaro.org/download"),
    E("garuda", "Linux", "Garuda Linux", "garudalinux", "Garuda_Linux", "Arch-based, gaming-focused with eye-candy.",
      type="page", url="https://garudalinux.org/downloads"),
    E("cachyos", "Linux", "CachyOS", "cachyos", "CachyOS", "Arch-based, tuned for speed.",
      type="page", url="https://cachyos.org/download/"),
    E("zorin", "Linux", "Zorin OS", "zorin", "Zorin_OS", "Windows-like layout, easy switch from Windows.",
      type="page", url="https://zorin.com/os/download/"),
    E("mx", "Linux", "MX Linux", "mxlinux", "MX_Linux", "Stable, lightweight Debian-based desktop.",
      type="page", url="https://mxlinux.org/download-links/"),
    E("opensuse", "Linux", "openSUSE", "opensuse", "OpenSUSE", "Leap (stable) or Tumbleweed (rolling).",
      type="page", url="https://get.opensuse.org/"),
    E("nixos", "Linux", "NixOS", "nixos", "NixOS", "Declarative, reproducible Linux.",
      type="page", url="https://nixos.org/download/"),
    E("elementary", "Linux", "elementary OS", "elementary", "Elementary_OS", "Clean, Mac-like Linux desktop.",
      type="page", url="https://elementary.io"),
    E("pearos", "Linux", "pearOS", None, "PearOS", "macOS-styled Arch + KDE desktop. Young project: its installer wipes a whole drive.",
      type="page", url="https://pearos.xyz"),
    E("void", "Linux", "Void Linux", "voidlinux", "Void_Linux", "Independent, rolling, runit-based (no systemd).",
      type="page", url="https://voidlinux.org/download/"),
    E("tinycore", "Linux", "Tiny Core Linux", None, "Tiny_Core_Linux", "Minimal Linux (around 20 MB) that runs from RAM.",
      type="page", url="http://www.tinycorelinux.net/downloads.html"),
    E("linuxlite", "Linux", "Linux Lite", None, "Linux_Lite", "Beginner-friendly, lightweight Xfce distro for older PCs.",
      type="page", url="https://www.linuxliteos.com/download.php"),
    E("astra", "Linux", "Astra Linux", None, "Astra_Linux", "Russian Debian-based OS. Common Edition is free for personal, non-commercial use; the site is mostly Russian.",
      type="page", url="https://astralinux.ru/products/astra-linux-common-edition/"),
    E("bazzite", "Gaming", "Bazzite", None, "Bazzite", "Immutable, Fedora-based, SteamOS-like gaming OS for PCs and handhelds.",
      type="page", url="https://bazzite.gg"),
    E("nobara", "Gaming", "Nobara", None, "Nobara_Project", "Fedora tuned for gaming and content creation.",
      type="page", url="https://nobaraproject.org/download-nobara/"),
    E("steamos", "Gaming", "SteamOS", "steam", "SteamOS", "Valve's Arch-based OS. The official image is the Steam Deck / AMD handheld recovery image, not a general PC installer.",
      type="page", url="https://store.steampowered.com/steamos/download/"),
    E("ubuntu-srv", "Server / BSD", "Ubuntu Server 24.04", "ubuntu", "Ubuntu_(operating_system)", "Popular server Linux.",
      url="https://releases.ubuntu.com/24.04/", rx=r"ubuntu-24\.04[\d.]*-live-server-amd64\.iso", sums="SHA256SUMS"),
    E("alpine", "Server / BSD", "Alpine Linux", "alpinelinux", "Alpine_Linux", "Tiny, secure, container-friendly.",
      url="https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/x86_64/",
      rx=r"alpine-standard-[\d.]+-x86_64\.iso", sums="{file}.sha256"),
    E("freebsd", "Server / BSD", "FreeBSD", "freebsd", "FreeBSD", "Rock-solid BSD for servers.",
      type="page", url="https://www.freebsd.org/where/"),
    E("openbsd", "Server / BSD", "OpenBSD", "openbsd", "OpenBSD", "Security-focused BSD.",
      type="page", url="https://www.openbsd.org/faq/faq4.html#Download"),
    E("rocky", "Server / BSD", "Rocky Linux", "rockylinux", "Rocky_Linux", "Enterprise Linux, RHEL-compatible.",
      type="page", url="https://rockylinux.org/download"),
    E("win11", "Windows", "Windows 11", "windows11", "Windows_11", "Official free ISO from Microsoft.",
      type="page", url="https://www.microsoft.com/software-download/windows11"),
    E("win10", "Windows", "Windows 10", "windows", "Windows_10", "Official free ISO from Microsoft.",
      type="page", url="https://www.microsoft.com/software-download/windows10"),
    E("tiny11", "Modified", "Tiny11 Builder", "windows11", "Windows_11",
      "NTDEV's app: choose Tiny11, Tiny11 Core or custom removals, and it builds a slimmed Windows 11 ISO from YOUR Microsoft ISO.",
      type="page", url="https://github.com/ntdevlabs/tiny11builder"),
    E("nano11", "Modified", "Nano11 Builder", "windows11", "Windows_11",
      "NTDEV's extreme PowerShell script: a ~2-3 GB Windows 11 for VMs and testing. Experimental, no updates.",
      type="page", url="https://github.com/ntdevlabs/nano11"),
    E("atlas", "Modified", "AtlasOS", None, "Windows_11",
      "Privacy/performance-tuned Windows. No ISO is shipped: you apply the Atlas playbook with AME Wizard to official Windows.",
      type="page", url="https://atlasos.net"),
    E("ltsc", "Modified", "Windows LTSC (Evaluation)", "windows11", "Windows_11",
      "Microsoft's own lean long-term-servicing editions, free 90-day evaluation ISOs from the Evaluation Center.",
      type="page", url="https://www.microsoft.com/evalcenter"),
    E("rufus", "Modified", "Rufus", None, "Rufus_(software)",
      "Writes ISOs to USB and can skip Windows 11 TPM / account requirements when installing.",
      type="page", url="https://rufus.ie"),
    # Internet Archive: older, freely licensed systems
    E("ia-freedos", "Retro (IA)", "FreeDOS", None, "FreeDOS", "Free DOS-compatible OS.", type="ia", q="freedos"),
    E("ia-slack", "Retro (IA)", "Slackware", "slackware", "Slackware", "Oldest surviving Linux distro.", type="ia", q="slackware"),
    E("ia-debian", "Retro (IA)", "Debian (old)", "debian", "Debian", "Historic Debian releases.", type="ia", q="debian"),
    E("ia-rh", "Retro (IA)", "Red Hat / Fedora Core", "redhat", "Red_Hat_Linux", "Classic Red Hat Linux era.",
      type="ia", q='"red hat linux" OR "fedora core"'),
    E("ia-ubuntu", "Retro (IA)", "Ubuntu / Mint (old)", "ubuntu", "Ubuntu_(operating_system)", "Early Ubuntu and Mint.",
      type="ia", q='ubuntu OR "linux mint"'),
    E("ia-bsd", "Retro (IA)", "BSDs (old)", "freebsd", "Berkeley_Software_Distribution", "Old FreeBSD/NetBSD/OpenBSD.",
      type="ia", q="freebsd OR netbsd OR openbsd"),
    E("ia-minix", "Retro (IA)", "Minix", None, "Minix", "Tanenbaum's teaching OS.", type="ia", q="minix"),
    E("ia-plan9", "Retro (IA)", "Plan 9", None, "Plan_9_from_Bell_Labs", "Bell Labs' successor to Unix.", type="ia", q='"plan 9"'),
    E("ia-haiku", "Retro (IA)", "Haiku / ReactOS", "haiku", "Haiku_(operating_system)", "BeOS-inspired and NT-compatible OSes.",
      type="ia", q="haiku OR reactos"),
    E("ia-suse", "Retro (IA)", "SUSE / Mandrake / Gentoo", "suse", "SUSE_Linux", "Classic 2000s distros.",
      type="ia", q="suse OR mandrake OR mandriva OR gentoo"),
]


def _v(label, url, rx, sums="SHA256SUMS"):
    return dict(label=label, url=url, rx=rx, sums=sums)


_UB = ("26.04", "24.04", "22.04")
_DEB = "https://cdimage.debian.org/debian-cd/current"
_ALP = "https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/x86_64/"
_KALI = "https://cdimage.kali.org/current/"


def _flavor(name):
    return [_v(f"{v} LTS", f"https://cdimage.ubuntu.com/{name}/releases/{v}/release/",
               rf"{name}-{re.escape(v)}[\d.]*-desktop-amd64\.iso") for v in _UB]


# Cards with several editions get a picker. Each variant overrides url / rx / sums.
VARIANTS = {
    "ubuntu": [_v(f"{v} LTS", f"https://releases.ubuntu.com/{v}/", rf"ubuntu-{re.escape(v)}[\d.]*-desktop-amd64\.iso") for v in _UB],
    "ubuntu-srv": [_v(f"{v} LTS", f"https://releases.ubuntu.com/{v}/", rf"ubuntu-{re.escape(v)}[\d.]*-live-server-amd64\.iso") for v in _UB],
    "lubuntu": _flavor("lubuntu"), "xubuntu": _flavor("xubuntu"), "kubuntu": _flavor("kubuntu"),
    "debian": [
        _v("Netinst (small installer)", f"{_DEB}/amd64/iso-cd/", r"debian-[\d.]+-amd64-netinst\.iso"),
        _v("DVD-1 (full, offline)", f"{_DEB}/amd64/iso-dvd/", r"debian-[\d.]+-amd64-DVD-1\.iso"),
        *[_v(f"Live {lbl}", f"{_DEB}-live/amd64/iso-hybrid/", rf"debian-live-[\d.]+-amd64-{k}\.iso")
          for lbl, k in (("GNOME", "gnome"), ("KDE Plasma", "kde"), ("Xfce", "xfce"), ("(text only)", "standard"))]],
    "alpine": [_v(lbl, _ALP, rf"alpine-{k}-[\d.]+-x86_64\.iso", "{file}.sha256")
               for lbl, k in (("Standard", "standard"), ("Extended", "extended"), ("Virtual (for VMs)", "virt"))],
    "kali": [_v("Installer (offline)", _KALI, r"kali-linux-[\d.]+-installer-amd64\.iso"),
             _v("Netinstaller (small)", _KALI, r"kali-linux-[\d.]+-installer-netinst-amd64\.iso"),
             _v("Live", _KALI, r"kali-linux-[\d.]+-live-amd64\.iso")],
}
NAMES = {"ubuntu": "Ubuntu Desktop", "ubuntu-srv": "Ubuntu Server", "lubuntu": "Lubuntu", "xubuntu": "Xubuntu", "kubuntu": "Kubuntu"}
for _e in CATALOG:
    if _e["id"] in VARIANTS:
        _e["variants"] = VARIANTS[_e["id"]]
    if _e["id"] in NAMES:
        _e["name"] = NAMES[_e["id"]]
ENT = {e["id"]: e for e in CATALOG}
JOBS = {}
LAST = [time.time()]  # last time the page checked in


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def resolve(e, v=0):
    if e.get("variants"):
        e = {**e, **e["variants"][v]}
    base = e["url"]
    names = sorted(set(re.findall(e["rx"], fetch(base))),
                   key=lambda n: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", n)])
    if not names:
        raise RuntimeError("No matching ISO found at the mirror.")
    name, sha = names[-1], None
    try:
        for l in fetch(base + e["sums"].replace("{file}", name)).splitlines():
            m = re.match(r"([0-9a-fA-F]{64})\s+\*?(\S+)", l)
            if m and m.group(2) == name:
                sha = m.group(1).lower()
    except Exception:
        pass
    return base + name, name, sha


# ---------- per-user settings (survive restarts, whatever port the app uses) ----------
def config_dir():
    d = os.environ.get("ISOGRABBER_CONFIG_DIR")
    if not d:
        if sys.platform == "win32":
            base = os.environ.get("APPDATA") or os.path.expanduser("~")
        elif sys.platform == "darwin":
            base = os.path.expanduser("~/Library/Application Support")
        else:
            base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
        d = os.path.join(base, "ISOGrabber")
    return d


SLOCK = threading.Lock()


def load_settings():
    try:
        with open(os.path.join(config_dir(), "settings.json"), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def save_settings(upd, **trusted):
    ok = {}
    for k, v in upd.items():
        isint = isinstance(v, int) and not isinstance(v, bool)
        if k == "theme" and v in ("light", "dark"):
            ok[k] = v
        elif k == "dest" and isinstance(v, str) and len(v) < 1024:
            ok[k] = v
        elif k == "bg" and isinstance(v, str) and re.fullmatch(r"[a-z0-9-]{1,24}", v):
            ok[k] = v
        elif k in ("vol", "dim", "blur") and isint and 0 <= v <= 100:
            ok[k] = v
        elif k == "glass" and isinstance(v, bool):
            ok[k] = v
    with SLOCK:
        cur = load_settings()
        cur.update(ok)
        cur.update(trusted)
        os.makedirs(config_dir(), exist_ok=True)
        tmp = os.path.join(config_dir(), "settings.json.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cur, f)
        os.replace(tmp, os.path.join(config_dir(), "settings.json"))
    return cur


# ---------- custom background image (stored in the settings folder) ----------
MIME = {"jpg": "image/jpeg", "png": "image/png", "gif": "image/gif", "webp": "image/webp"}


def img_ext(b):
    if b[:3] == b"\xff\xd8\xff":
        return "jpg"
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if b[:4] == b"GIF8":
        return "gif"
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        return "webp"


def bg_file():
    for ext in MIME:
        p = os.path.join(config_dir(), "background." + ext)
        if os.path.isfile(p):
            return p, ext
    return None, None


def clear_bg():
    for ext in MIME:
        p = os.path.join(config_dir(), "background." + ext)
        if os.path.isfile(p):
            os.remove(p)


# ---------- find .iso files already on this computer ----------
SKIP_ANY = {"node_modules", ".git", "__pycache__", "site-packages", "$recycle.bin", "system volume information",
            "appdata", "lost+found", ".cache"}
WIN_ROOT_SKIP = {"windows", "program files", "program files (x86)", "programdata", "$recycle.bin",
                 "system volume information", "recovery", "$windows.~bt", "perflogs", "msocache"}
SCANS, HASHES, FOUND = {}, {}, set()


def win_drives():
    import ctypes
    out, mask = [], ctypes.windll.kernel32.GetLogicalDrives()
    for i in range(26):
        root = f"{chr(65 + i)}:\\"
        if mask & (1 << i) and ctypes.windll.kernel32.GetDriveTypeW(root) in (2, 3):  # removable or fixed
            out.append(root)
    return out


def scan_roots(mode, dest=None, folder=None):
    """Return (folders to scan, apply Windows system-folder skips)."""
    home, rs = os.path.expanduser("~"), False
    if mode == "folder":
        roots = [folder] if folder else []
    elif mode == "full":
        if sys.platform == "win32":
            try:
                roots, rs = win_drives(), True
            except Exception:
                roots = [home]
        elif sys.platform == "darwin":
            vols = os.listdir("/Volumes") if os.path.isdir("/Volumes") else []
            roots = [home] + [v for v in (os.path.join("/Volumes", x) for x in vols) if not os.path.islink(v)]
        else:
            roots = [home, "/mnt", "/media", "/run/media", "/srv", "/opt", "/var/lib/libvirt", "/var/lib/vz"]
    else:
        names = ("Downloads", "Desktop", "Documents", "Videos", "Movies", "Public", "OneDrive")
        roots = ([os.path.expanduser(dest)] if dest else []) + [os.path.join(home, n) for n in names]
    out = []
    for r in sorted({os.path.realpath(r) for r in roots}, key=len):
        if os.path.isdir(r) and not any(r == o or r.startswith(o.rstrip(os.sep) + os.sep) for o in out):
            out.append(r)
    return out, rs


def scan_worker(sid, roots, rs):
    s = SCANS[sid]
    try:
        stack = [(r, 0) for r in reversed(roots)]
        while stack and not s["cancel"]:
            d, depth = stack.pop()
            s["dirs"] += 1
            if s["dirs"] % 40 == 0:
                s["current"] = d
            try:
                it = os.scandir(d)
            except OSError:
                continue
            with it:
                for e in it:
                    if s["cancel"]:
                        break
                    try:
                        if e.is_symlink():
                            continue
                        low = e.name.lower()
                        if e.is_dir(follow_symlinks=False):
                            if low not in SKIP_ANY and not (rs and depth == 0 and low in WIN_ROOT_SKIP):
                                stack.append((e.path, depth + 1))
                        elif low.endswith(".iso") and e.is_file(follow_symlinks=False):
                            st = e.stat(follow_symlinks=False)
                            FOUND.add(e.path)
                            s["found"].append(dict(path=e.path, name=e.name, size=st.st_size, mtime=int(st.st_mtime)))
                            if len(s["found"]) >= 1000:
                                s["capped"] = s["cancel"] = True
                                break
                    except OSError:
                        continue
    except Exception as ex:
        s["error"] = str(ex)
    finally:
        s.update(running=False, current="")


def hash_worker(hid, path):
    h = HASHES[hid]
    try:
        h["total"] = os.path.getsize(path)
        sha = hashlib.sha256()
        with open(path, "rb") as f:
            while chunk := f.read(1 << 20):
                sha.update(chunk)
                h["done"] += len(chunk)
        h["sha256"] = sha.hexdigest()
    except Exception as ex:
        h["error"] = str(ex)
    finally:
        h["running"] = False


class NoSpace(Exception):
    pass


def human(n):
    n = float(n)
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {u}" if u == "B" else f"{n:.1f} {u}"
        n /= 1024
    return f"{n:.1f} TB"


def download(jid, url, path, algo, want):
    """Download to <path>.part (resuming after drops), verify the checksum, then move into place."""
    j = JOBS[jid]
    j.update(run=True, status="running", msg="Starting...", done=0, total=0)
    part = path + ".part"
    try:
        err = None
        for attempt in range(6):
            have = os.path.getsize(part) if os.path.exists(part) else 0
            hdr = dict(UA)
            if have:
                hdr["Range"] = f"bytes={have}-"
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=30) as r:
                    cl = int(r.headers.get("Content-Length") or 0)
                    if have and r.status != 206:  # server ignored the Range request: start over
                        have = 0
                    total = have + cl if cl else 0
                    j["total"], j["done"] = total, have
                    if total:  # disk-space check before writing anything
                        folder = os.path.dirname(path) or "."
                        free = shutil.disk_usage(folder).free
                        need = total - have
                        if need + max(need // 100, 50 << 20) > free:
                            raise NoSpace(f"Not enough free space: this needs {human(need)} but only {human(free)} is free in {folder}.")
                    with open(part, "ab" if have else "wb") as f:
                        while chunk := r.read(1 << 20):
                            f.write(chunk)
                            j["done"] += len(chunk)
                            j["msg"] = f"{human(j['done'])} / {human(total)}" if total else human(j["done"])
                if total and os.path.getsize(part) < total:
                    raise ConnectionError("connection closed early")
                err = None
                break
            except urllib.error.HTTPError as ex:
                if ex.code == 416 and have:  # the partial file is already complete
                    err = None
                    break
                if ex.code < 500:
                    raise
                err = ex
            except NoSpace:
                raise
            except (OSError, http.client.HTTPException) as ex:  # dropped connection, timeout, DNS...
                err = ex
            if attempt == 5:
                raise err
            wait = min(2 ** attempt, 30)
            j["msg"] = f"Connection problem ({err}). Retrying in {wait}s ({attempt + 1}/5), resuming where it stopped..."
            time.sleep(wait)
        size = os.path.getsize(part)
        j.update(status="verifying", done=0, total=size, msg="Verifying checksum...")
        if want:
            h = hashlib.new(algo)
            with open(part, "rb") as f:
                while chunk := f.read(1 << 20):
                    h.update(chunk)
                    j["done"] += len(chunk)
                    j["msg"] = f"Verifying {algo.upper()}... {j['done'] * 100 // max(size, 1)}%"
            if h.hexdigest() != want.lower():
                os.remove(part)
                j.update(status="bad", msg=f"{algo.upper()} MISMATCH: the file was damaged, so it was deleted. Press Retry to download it again.")
                return
        os.replace(part, path)
        j.update(status="ok" if want else "saved", done=size,
                 msg=f"Saved to {path} - {algo.upper()} verified OK" if want else f"Saved to {path} (no checksum available to verify)")
    except Exception as ex:
        j.update(status="failed", msg=f"Failed: {ex}" + ("" if isinstance(ex, NoSpace) else " - press Retry to resume."))
    finally:
        j["run"] = False


def reveal(path):
    """Show a finished file in the system file manager."""
    env = dict(os.environ)
    if getattr(sys, "frozen", False):  # keep bundled libs out of system tools (Linux)
        if "LD_LIBRARY_PATH_ORIG" in env:
            env["LD_LIBRARY_PATH"] = env["LD_LIBRARY_PATH_ORIG"]
        else:
            env.pop("LD_LIBRARY_PATH", None)
    if sys.platform == "win32":
        subprocess.Popen(["explorer", "/select," + os.path.normpath(path)])
    elif sys.platform == "darwin":
        subprocess.Popen(["open", "-R", path])
    else:
        subprocess.Popen(["xdg-open", os.path.dirname(path)], env=env)


def pick_folder():
    import shutil
    env = dict(os.environ)  # frozen Linux builds must not leak their bundled libs into system dialogs
    if getattr(sys, "frozen", False):
        if "LD_LIBRARY_PATH_ORIG" in env:
            env["LD_LIBRARY_PATH"] = env["LD_LIBRARY_PATH_ORIG"]
        else:
            env.pop("LD_LIBRARY_PATH", None)
    try:
        if sys.platform == "darwin":  # native macOS dialog (Tk must not run off the main thread there)
            r = subprocess.run(["osascript", "-e", 'POSIX path of (choose folder with prompt "Save ISOs to...")'],
                               capture_output=True, text=True)
            return r.stdout.strip()
        if sys.platform.startswith("linux"):
            for cmd in (["zenity", "--file-selection", "--directory"],
                        ["kdialog", "--getexistingdirectory", os.path.expanduser("~")]):
                if shutil.which(cmd[0]):
                    return subprocess.run(cmd, capture_output=True, text=True, env=env).stdout.strip()
    except Exception:
        pass
    if getattr(sys, "frozen", False):  # packaged exe: sys.executable is not Python
        import tkinter as t, tkinter.filedialog as f
        r = t.Tk()
        r.withdraw()
        r.attributes("-topmost", True)
        d = f.askdirectory()
        r.destroy()
        return d
    code = ("import tkinter as t,tkinter.filedialog as f;r=t.Tk();r.withdraw();"
            "r.attributes('-topmost',True);print(f.askdirectory())")
    return subprocess.run([sys.executable, "-c", code], capture_output=True, text=True).stdout.strip()


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def out(self, obj, code=200, ctype="application/json"):
        b = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path == "/":
                return self.out(PAGE.encode(), ctype="text/html; charset=utf-8")
            if u.path == "/api/catalog":
                return self.out({"catalog": CATALOG, "dest": os.path.join(os.path.expanduser("~"), "Downloads"),
                                 "version": VERSION, "repo": REPO, "settings": load_settings()})
            if u.path == "/music":  # music.mp3 next to the app, or bundled inside the exe
                dirs = [os.path.dirname(sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__))]
                if getattr(sys, "_MEIPASS", None):
                    dirs.append(sys._MEIPASS)
                for d in dirs:
                    for n, ct in (("music.mp3", "audio/mpeg"), ("music.m4a", "audio/mp4"),
                                  ("music.ogg", "audio/ogg"), ("music.wav", "audio/wav")):
                        fp = os.path.join(d, n)
                        if os.path.isfile(fp):
                            with open(fp, "rb") as f:
                                return self.out(f.read(), ctype=ct)
                return self.out({}, 404)
            if u.path == "/bg":
                p, ext = bg_file()
                if not p:
                    return self.out({}, 404)
                with open(p, "rb") as f:
                    return self.out(f.read(), ctype=MIME[ext])
            if u.path == "/api/scan":
                s = SCANS[q["id"][0]]
                since = int(q.get("since", ["0"])[0])
                return self.out({"running": s["running"], "dirs": s["dirs"], "current": s["current"], "capped": s["capped"],
                                 "error": s["error"], "found": s["found"][since:]})
            if u.path == "/api/hash":
                return self.out(HASHES[q["id"][0]])
            if u.path == "/api/jobs":
                LAST[0] = time.time()
                return self.out(JOBS)
            if u.path == "/api/pick":
                if self.headers.get("X-ISO") != "1":
                    return self.out({}, 403)
                return self.out({"path": pick_folder()})
            if u.path == "/api/ia/search":
                qq = f'({ENT[q["id"][0]]["q"]}) AND format:"ISO Image"'
                url = (f"{IA}/advancedsearch.php?q={urllib.parse.quote(qq)}&fl[]=identifier&fl[]=title"
                       "&fl[]=downloads&sort[]=downloads+desc&rows=60&output=json")
                return self.out({"items": json.loads(fetch(url))["response"]["docs"]})
            if u.path == "/api/ia/files":
                fs = json.loads(fetch(f"{IA}/metadata/{urllib.parse.quote(q['id'][0])}")).get("files", [])
                ok = lambda f: f["name"].lower().endswith((".iso", ".img", ".zip", ".7z"))
                fs = [f for f in fs if ok(f) and f.get("source") == "original"] or \
                     [f for f in fs if f["name"].lower().endswith(".iso")]
                return self.out({"files": [dict(name=f["name"], size=f.get("size", 0), md5=f.get("md5")) for f in fs]})
            self.out({}, 404)
        except Exception as ex:
            self.out({"error": str(ex)}, 500)

    def do_POST(self):
        try:
            posts = ("/api/dl", "/api/retry", "/api/open", "/api/settings", "/api/bg", "/api/bg/clear",
                     "/api/scan", "/api/scan/cancel", "/api/reveal", "/api/hash")
            if self.headers.get("X-ISO") != "1" or self.path not in posts:
                return self.out({}, 403)
            n = int(self.headers.get("Content-Length") or 0)
            if n > 16 << 20:
                return self.out({"error": "That file is too large."}, 413)
            raw = self.rfile.read(n)
            if self.path == "/api/bg":
                ext = img_ext(raw)
                if not ext:
                    return self.out({"error": "That doesn't look like a JPG, PNG, WebP or GIF image."}, 400)
                os.makedirs(config_dir(), exist_ok=True)
                clear_bg()
                with open(os.path.join(config_dir(), "background." + ext), "wb") as f:
                    f.write(raw)
                return self.out({"settings": save_settings({"bg": "custom"}, bgv=int(time.time()))})
            b = json.loads(raw or b"{}")
            if self.path == "/api/bg/clear":
                clear_bg()
                return self.out({"settings": save_settings({"bg": "default"})})
            if self.path == "/api/settings":
                return self.out({"settings": save_settings(b)})
            if self.path == "/api/scan":
                roots, rs = scan_roots(b.get("mode"), b.get("dest"), b.get("path"))
                if not roots:
                    return self.out({"error": "No folders to scan."}, 400)
                for s in SCANS.values():
                    s["cancel"] = True
                sid = uuid.uuid4().hex[:8]
                SCANS[sid] = dict(found=[], dirs=0, current="", running=True, cancel=False, capped=False, error=None)
                threading.Thread(target=scan_worker, args=(sid, roots, rs), daemon=True).start()
                return self.out({"scan": sid})
            if self.path == "/api/scan/cancel":
                if b.get("id") in SCANS:
                    SCANS[b["id"]]["cancel"] = True
                return self.out({"ok": True})
            if self.path in ("/api/reveal", "/api/hash"):
                p = b.get("path")
                if p not in FOUND or not os.path.isfile(p):  # only files the scan found
                    return self.out({"error": "File not found."}, 404)
                if self.path == "/api/reveal":
                    reveal(p)
                    return self.out({"ok": True})
                hid = uuid.uuid4().hex[:8]
                HASHES[hid] = dict(done=0, total=0, running=True, sha256=None, error=None)
                threading.Thread(target=hash_worker, args=(hid, p), daemon=True).start()
                return self.out({"hash": hid})
            if self.path == "/api/retry":
                j = JOBS[b["job"]]
                if j.get("run") or j.get("status") not in ("failed", "bad"):
                    return self.out({"error": "Nothing to retry."}, 400)
                j["run"] = True
                threading.Thread(target=download, args=(b["job"], *j["args"]), daemon=True).start()
                return self.out({"ok": True})
            if self.path == "/api/open":
                p = JOBS[b["job"]].get("path")
                if not p or not os.path.exists(p):
                    return self.out({"error": "The file was not found."}, 404)
                reveal(p)
                return self.out({"ok": True})
            dest = os.path.expanduser(b["dest"])
            os.makedirs(dest, exist_ok=True)
            if "ia" in b:
                name, ident = os.path.basename(b["name"]), b["ia"]
                url = f"{IA}/download/{urllib.parse.quote(ident)}/{urllib.parse.quote(b['name'])}"
                algo, want = "md5", b.get("md5")
            else:
                e = ENT[b["id"]]
                v = int(b.get("v", 0))
                if e.get("variants") and not 0 <= v < len(e["variants"]):
                    raise ValueError("Unknown edition.")
                url, name, want = resolve(e, v)
                algo = "sha256"
            jid = uuid.uuid4().hex[:8]
            path = os.path.join(dest, name)
            JOBS[jid] = dict(name=name, done=0, total=0, msg="Starting...", run=True, status="running",
                             path=path, args=(url, path, algo, want))
            threading.Thread(target=download, args=(jid, url, path, algo, want), daemon=True).start()
            self.out({"job": jid})
        except Exception as ex:
            self.out({"error": str(ex)}, 500)


PAGE = r"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><script>document.documentElement.dataset.theme=localStorage.theme||(matchMedia("(prefers-color-scheme: light)").matches?"light":"dark")</script>
<title>ISO Grabber</title><link rel="icon" href="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMDI0IDEwMjQiPjxkZWZzPjxsaW5lYXJHcmFkaWVudCBpZD0iYiIgeDE9IjAiIHkxPSIwIiB4Mj0iMSIgeTI9IjEiPjxzdG9wIG9mZnNldD0iMCIgc3RvcC1jb2xvcj0iIzZjOGNmZiIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzJiMmQ3YSIvPjwvbGluZWFyR3JhZGllbnQ+PGxpbmVhckdyYWRpZW50IGlkPSJkIiB4MT0iMCIgeTE9IjAiIHgyPSIwIiB5Mj0iMSI+PHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjZmZmIi8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjZGZlNWZmIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjEwMjQiIGhlaWdodD0iMTAyNCIgcng9IjIzMCIgZmlsbD0idXJsKCNiKSIvPjxjaXJjbGUgY3g9IjUxMiIgY3k9IjUxMiIgcj0iMzMwIiBmaWxsPSJ1cmwoI2QpIi8+PGNpcmNsZSBjeD0iNTEyIiBjeT0iNTEyIiByPSIyNTAiIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2M5ZDNmZiIgc3Ryb2tlLXdpZHRoPSIxMiIvPjxwYXRoIGQ9Ik00ODAgMzE4SDU0NFY1MDhINjUyTDUxMiA2NzIgMzcyIDUwOEg0ODBaIiBmaWxsPSIjNGM2ZmZmIiBzdHJva2U9IiM0YzZmZmYiIHN0cm9rZS13aWR0aD0iMzYiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4="><style>
:root,[data-theme=dark]{color-scheme:dark;--bg:#04060c;--card:#0a0f1e;--line:#17224a;--tx:#e9efff;--mut:#8a97b8;--ac:#3d7bff;--glow:#0b1e5c;--tile:#101a3a;--hov:#0f1733;--bar:#060a16ee;--shade:#000c}
[data-theme=light]{color-scheme:light;--bg:#f3f6fc;--card:#fff;--line:#dbe2f1;--tx:#111830;--mut:#5a6682;--ac:#2f62ff;--glow:#d8e4ff;--tile:#e6edff;--hov:#eef2fc;--bar:#ffffffee;--shade:#0008}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(1100px 500px at 10% -10%,var(--glow),transparent),var(--bg);color:var(--tx);font:15px system-ui,sans-serif;padding-bottom:110px}
header{display:flex;gap:16px;align-items:center;flex-wrap:wrap;padding:18px 28px;border-bottom:1px solid var(--line)}
h1{font-size:20px;margin:0 auto 0 0;letter-spacing:.3px}h1 span{color:var(--ac)}
.dest{display:flex;gap:8px;align-items:center;color:var(--mut)}
input{background:var(--card);border:1px solid var(--line);color:var(--tx);border-radius:10px;padding:9px 12px;width:300px}
button,.btn{background:var(--ac);color:#fff;border:0;border-radius:10px;padding:9px 16px;font:inherit;cursor:pointer;text-decoration:none;display:inline-block}
button.g{background:var(--card);color:var(--tx);border:1px solid var(--line)}button:hover,.btn:hover{filter:brightness(1.12)}
#tabs{display:flex;gap:8px;flex-wrap:wrap;padding:16px 28px 0}.tab{background:none;border:1px solid var(--line);color:var(--mut);border-radius:20px;padding:6px 14px}
.tab.on{background:var(--ac);color:#fff;border-color:var(--ac)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:16px;padding:20px 28px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px;display:flex;flex-direction:column;gap:10px;cursor:pointer;transition:.15s}
.card:hover{transform:translateY(-3px);border-color:var(--ac)}small,.mut{color:var(--mut);font-size:12px}
.ico{width:48px;height:48px;border-radius:12px;background:var(--tile);display:grid;place-items:center;font-weight:700;font-size:22px;flex:none}.ico img{width:28px;height:28px}
#m{position:fixed;inset:0;background:var(--shade);display:none;place-items:center;z-index:5}
.m{background:var(--card);border:1px solid var(--line);width:min(840px,94%);max-height:88vh;overflow:auto;border-radius:20px;padding:24px;display:flex;flex-direction:column;gap:14px}
.top{display:flex;gap:14px;align-items:center}.top h2{margin:0}.x{margin-left:auto;background:none;font-size:26px;padding:0 8px}
.shots{display:flex;gap:10px;overflow-x:auto}.shots img{height:160px;border-radius:10px;border:1px solid var(--line)}
.list{max-height:200px;overflow:auto;border:1px solid var(--line);border-radius:12px}
.row{display:flex;justify-content:space-between;gap:10px;padding:9px 12px;border-bottom:1px solid var(--line);cursor:pointer}.row:hover{background:var(--hov)}
#jobs{position:fixed;left:0;right:0;bottom:0;background:var(--bar);border-top:1px solid var(--line);padding:8px 28px;display:flex;flex-direction:column;gap:6px;backdrop-filter:blur(8px)}
.job{display:grid;grid-template-columns:240px 1fr 2fr 110px;gap:12px;align-items:center}.pb{height:6px;background:var(--line);border-radius:4px}.pb i{display:block;height:100%;background:var(--ac);border-radius:4px}
#mp{position:fixed;right:16px;bottom:90px;z-index:6;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:8px;box-shadow:0 10px 40px #0006;max-width:calc(100vw - 32px)}#mp{min-width:300px}.mrow{display:flex;gap:10px;align-items:center;padding:8px 4px 2px;font-size:12px;color:var(--mut)}.mrow input{flex:1;accent-color:var(--ac)}#mnote{display:block;color:var(--mut);font-size:12px;padding:0 4px}[hidden]{display:none!important}
#upd{display:flex;gap:14px;align-items:center;padding:10px 28px;background:var(--ac);color:#fff}#upd a{color:#fff;font-weight:600}#upd button{margin-left:auto;background:none;padding:0 6px;font-size:20px}
select{background:var(--card);color:var(--tx);border:1px solid var(--line);border-radius:10px;padding:9px 12px;font:inherit}
.job button{padding:4px 12px;font-size:12px}.job.failed .pb i,.job.bad .pb i{background:#e5484d}.job.ok .pb i,.job.saved .pb i{background:#2fb344}
[data-theme=dark]{--gbg:rgba(16,24,52,.42);--gline:rgba(255,255,255,.16)}
[data-theme=light]{--gbg:rgba(255,255,255,.5);--gline:rgba(255,255,255,.75)}
#bg{position:fixed;inset:-30px;z-index:-1;background-size:cover;background-position:center;pointer-events:none;display:none}
#bgdim{position:fixed;inset:0;z-index:-1;background:var(--bg);pointer-events:none;opacity:0}
#cust{position:fixed;top:70px;right:16px;z-index:7;width:340px;max-width:calc(100vw - 32px);background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px;box-shadow:0 20px 60px #0006;display:flex;flex-direction:column;gap:10px}
#sw{display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
.swt{height:46px;border-radius:10px;border:2px solid var(--line);cursor:pointer;background-color:var(--bg);background-size:cover;background-position:center;display:flex;align-items:flex-end;justify-content:center;font-size:10px;padding-bottom:2px;text-shadow:0 1px 2px #0008;color:#fff}
.swt.on{border-color:var(--ac)}
#cust label{display:flex;gap:10px;align-items:center;font-size:13px;color:var(--mut)}#cust label input[type=range]{flex:1;accent-color:var(--ac);width:auto;padding:0}
.crow{display:flex;gap:8px;flex-wrap:wrap}
.card{position:relative;overflow:hidden}.card::after{content:"";position:absolute;inset:0;background:radial-gradient(170px circle at var(--mx,50%) var(--my,0),rgba(255,255,255,.17),transparent 65%);opacity:0;transition:opacity .2s;pointer-events:none}.card:hover::after{opacity:1}
.ico img,.ico span{position:relative;z-index:1}
body.glass .card{background:var(--gbg);-webkit-backdrop-filter:blur(16px) saturate(170%);backdrop-filter:blur(16px) saturate(170%);border-color:var(--gline);box-shadow:inset 0 1px 0 rgba(255,255,255,.3),inset 0 -1px 0 rgba(255,255,255,.05),0 10px 30px rgba(0,0,0,.2)}
body.glass .ico{position:relative;overflow:hidden;background:linear-gradient(145deg,rgba(255,255,255,.32),rgba(255,255,255,.07));border:1px solid rgba(255,255,255,.35);box-shadow:inset 0 1px 1px rgba(255,255,255,.6),inset 0 -8px 14px rgba(255,255,255,.07),0 6px 16px rgba(0,0,0,.22);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px)}
body.glass .ico::before{content:"";position:absolute;left:-15%;top:-35%;width:130%;height:75%;border-radius:50%;background:radial-gradient(ellipse at 30% 0%,rgba(255,255,255,.7),rgba(255,255,255,0) 70%);pointer-events:none}
body.glass header{background:var(--gbg);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);border-color:var(--gline)}
body.glass .tab,body.glass #q{background:var(--gbg);border-color:var(--gline);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}body.glass .tab.on{background:var(--ac)}
.srow{display:flex;gap:12px;align-items:center;justify-content:space-between;padding:10px 12px;border-bottom:1px solid var(--line)}
.sinfo{display:flex;flex-direction:column;gap:2px;min-width:0}.sinfo b,.sp{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sbtn{display:flex;gap:6px;flex:none}.sbtn button{padding:4px 10px;font-size:12px}.hs{word-break:break-all;color:var(--ac)}
#sst{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
</style>
<div id="bg"></div><div id="bgdim"></div>
<header><h1><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMDI0IDEwMjQiPjxkZWZzPjxsaW5lYXJHcmFkaWVudCBpZD0iYiIgeDE9IjAiIHkxPSIwIiB4Mj0iMSIgeTI9IjEiPjxzdG9wIG9mZnNldD0iMCIgc3RvcC1jb2xvcj0iIzZjOGNmZiIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzJiMmQ3YSIvPjwvbGluZWFyR3JhZGllbnQ+PGxpbmVhckdyYWRpZW50IGlkPSJkIiB4MT0iMCIgeTE9IjAiIHgyPSIwIiB5Mj0iMSI+PHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjZmZmIi8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjZGZlNWZmIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjEwMjQiIGhlaWdodD0iMTAyNCIgcng9IjIzMCIgZmlsbD0idXJsKCNiKSIvPjxjaXJjbGUgY3g9IjUxMiIgY3k9IjUxMiIgcj0iMzMwIiBmaWxsPSJ1cmwoI2QpIi8+PGNpcmNsZSBjeD0iNTEyIiBjeT0iNTEyIiByPSIyNTAiIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2M5ZDNmZiIgc3Ryb2tlLXdpZHRoPSIxMiIvPjxwYXRoIGQ9Ik00ODAgMzE4SDU0NFY1MDhINjUyTDUxMiA2NzIgMzcyIDUwOEg0ODBaIiBmaWxsPSIjNGM2ZmZmIiBzdHJva2U9IiM0YzZmZmYiIHN0cm9rZS13aWR0aD0iMzYiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4=" width="30" height="30" alt="" style="vertical-align:-7px;margin-right:9px">ISO <span>Grabber</span></h1>
<div class="dest">Save to<input id="dest"><button class="g" id="pick">Browse…</button></div><button class="g" id="music">♪ Play music</button><button class="g" id="abtn">Appearance</button><button class="g" id="theme"></button></header>
<div id="upd" hidden></div><div style="padding:16px 28px 0;display:flex;gap:10px;flex-wrap:wrap;align-items:center"><input id="q" placeholder="Search distros... (just start typing)" autocomplete="off" style="flex:1;min-width:220px;max-width:440px;width:auto"><button class="g" id="rnd">Random ISO</button><button class="g" id="scanbtn">Find ISOs on this PC</button></div><div id="tabs"></div><div class="grid" id="grid"></div>
<div id="m" onclick="if(event.target==this)closeM()"><div class="m" id="mc"></div></div><div id="cust" hidden><b>Background</b><div id="sw"></div>
<div class="crow"><button class="g" id="bgpick">Choose image…</button><button class="g" id="bgrm">Remove image</button><input id="bgfile" type="file" accept="image/*" hidden></div>
<label>Dim <input id="dim" type="range" min="0" max="80"></label><label>Blur <input id="blur" type="range" min="0" max="20"></label>
<label><input id="glass" type="checkbox"> Liquid glass finish</label><small id="bgnote" class="mut"></small></div>
<div id="jobs"></div><div id="mp" style="display:none"><div class="mrow"><b id="mname">♪ No track loaded</b></div><div class="mrow"><span>Volume</span><input id="vol" type="range" min="0" max="100"><button class="g tbtn" id="mpick" style="padding:4px 10px;font-size:12px">Choose file…</button></div><input id="mfile" type="file" accept="audio/*" hidden><small id="mnote"></small><audio id="au" loop preload="none"></audio></div>
<script>
const $=s=>document.querySelector(s),api=(p,o)=>fetch(p,o).then(r=>r.json()),H={'X-ISO':'1','Content-Type':'application/json'};
const CATS=['All','Linux','Gaming','Security','Server / BSD','Windows','Modified','Retro (IA)'];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let D,cat='All',cur,F=[],ident='',theme=localStorage.theme||(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');
let S={};
const sset=o=>{Object.assign(S,o);fetch('/api/settings',{method:'POST',headers:H,body:JSON.stringify(o)}).catch(()=>{})},post=(p,b)=>api(p,{method:'POST',headers:H,body:JSON.stringify(b)});
const human=n=>{n=+n;const u=['B','KB','MB','GB','TB'];let i=0;while(n>=1024&&i<4){n/=1024;i++}return (i?n.toFixed(1):n)+' '+u[i]};
const g3=(a,b,c)=>`radial-gradient(900px 600px at 10% 0%,${a},transparent 60%),radial-gradient(800px 600px at 90% 15%,${b},transparent 60%),radial-gradient(1000px 700px at 50% 110%,${c},transparent 60%)`;
const PRE={aurora:g3('rgba(0,230,160,.4)','rgba(130,90,255,.42)','rgba(0,150,255,.3)'),sunset:g3('rgba(255,140,60,.42)','rgba(255,70,140,.4)','rgba(120,60,200,.36)'),ocean:g3('rgba(0,170,255,.4)','rgba(0,90,200,.42)','rgba(0,220,200,.28)'),nebula:g3('rgba(220,60,255,.4)','rgba(60,90,255,.42)','rgba(255,90,160,.28)'),forest:g3('rgba(40,200,110,.34)','rgba(10,120,90,.4)','rgba(200,220,80,.2)'),mono:'linear-gradient(160deg,rgba(255,255,255,.1),rgba(0,0,0,.4))'};
const ico=e=>`<div class="ico">${e.icon?`<img src="https://cdn.simpleicons.org/${e.icon}${theme=='dark'?'/white':''}" alt="" onerror="this.outerHTML='<span>${e.name[0]}</span>'">`:`<span>${e.name[0]}</span>`}</div>`;
async function init(){D=await api('/api/catalog');S=D.settings||{};if(S.theme)theme=S.theme;$('#dest').value=S.dest||D.dest;$('#vol').value=mvol();
 $('#dest').onchange=()=>sset({dest:$('#dest').value});
 $('#pick').onclick=async()=>{const r=await api('/api/pick',{headers:H});if(r.path){$('#dest').value=r.path;sset({dest:r.path});if(cur)acts()}};
 $('#theme').onclick=()=>setTheme(theme=='dark'?'light':'dark');setTheme(theme,false);setInterval(poll,800);$('#q').oninput=render;
 $('#rnd').onclick=randomOS;$('#scanbtn').onclick=openScan;$('#abtn').onclick=e=>{e.stopPropagation();$('#cust').hidden=!$('#cust').hidden};
 initAppearance();applyBg();checkUpdate();
 $('#grid').addEventListener('mousemove',e=>{const c=e.target.closest('.card');if(c){const r=c.getBoundingClientRect();c.style.setProperty('--mx',(e.clientX-r.left)+'px');c.style.setProperty('--my',(e.clientY-r.top)+'px')}});
 document.addEventListener('click',e=>{if(!$('#cust').hidden&&!e.target.closest('#cust')&&e.target.id!='abtn')$('#cust').hidden=true})}
function setTheme(t,save=true){theme=t;try{localStorage.theme=t}catch(e){}if(save)sset({theme:t});document.documentElement.dataset.theme=t;$('#theme').textContent=t=='dark'?'Light mode':'Dark mode';if(D){render();if(cur&&$('.top .ico'))$('.top .ico').outerHTML=ico(cur)}}
function initAppearance(){$('#sw').innerHTML=['default',...Object.keys(PRE),'custom'].map(k=>`<div class="swt" data-k="${k}" style="${PRE[k]?'background-image:'+PRE[k]:''}">${k=='default'?'Default':k=='custom'?'Image':k}</div>`).join('');
 $('#sw').onclick=e=>{const t=e.target.closest('.swt');if(!t)return;const k=t.dataset.k;if(k=='custom'&&S.bg!='custom'){$('#bgfile').click();return}sset({bg:k});applyBg()};
 $('#bgpick').onclick=()=>$('#bgfile').click();
 $('#bgrm').onclick=async()=>{const r=await post('/api/bg/clear',{});S=r.settings||S;applyBg()};
 $('#bgfile').onchange=async function(){const f=this.files[0];this.value='';if(!f)return;$('#bgnote').textContent='Preparing image…';
  try{const r=await api('/api/bg',{method:'POST',headers:{'X-ISO':'1','Content-Type':'application/octet-stream'},body:await prepImg(f)});if(r.error)throw new Error(r.error);S=r.settings;$('#bgnote').textContent='';applyBg()}catch(e){$('#bgnote').textContent='Could not use that image: '+e.message}};
 $('#dim').oninput=function(){sset({dim:+this.value});applyBg()};$('#blur').oninput=function(){sset({blur:+this.value});applyBg()};
 $('#glass').onchange=function(){sset({glass:this.checked});applyBg()}}
async function prepImg(f){if(f.size>15e6&&f.type=='image/gif')throw new Error('GIF is too large (max 15 MB)');if(f.type=='image/gif')return f;const bm=await createImageBitmap(f),k=Math.min(1,2560/Math.max(bm.width,bm.height)),c=document.createElement('canvas');c.width=Math.round(bm.width*k);c.height=Math.round(bm.height*k);c.getContext('2d').drawImage(bm,0,0,c.width,c.height);return new Promise(r=>c.toBlob(r,'image/jpeg',.88))}
function applyBg(){const k=S.bg||'default',css=k=='custom'?`url(/bg?v=${S.bgv||0})`:(PRE[k]||''),el=$('#bg'),dim=S.dim??(k=='custom'?25:0);
 el.style.backgroundImage=css;el.style.display=css?'block':'none';el.style.filter=k=='custom'?`blur(${S.blur||0}px)`:'none';$('#bgdim').style.opacity=css?dim/100:0;
 document.body.classList.toggle('glass',!!css&&S.glass!==false);
 $('#dim').value=dim;$('#blur').value=S.blur||0;$('#blur').disabled=k!='custom';$('#glass').checked=S.glass!==false;
 document.querySelectorAll('.swt').forEach(s=>s.classList.toggle('on',s.dataset.k==k));
 const cs=document.querySelector('.swt[data-k=custom]');if(cs&&S.bgv)cs.style.backgroundImage=`url(/bg?v=${S.bgv})`}
let rolled=null;
function randomOS(){const L=visible(),P=L.length>1?L.filter(e=>e.id!=rolled):L;if(!P.length)return;const e=P[Math.floor(Math.random()*P.length)];rolled=e.id;show(e.id,true)}
let scanId=null,scanSince=0,scanTimer=null,scanRows=[];
function openScan(){cur=null;$('#m').style.display='grid';
 $('#mc').innerHTML=`<div class="top"><h2>Find ISOs on this computer</h2><button class="x" onclick="closeM()">×</button></div>
 <p class="mut" style="margin:0">Looks for .iso files on your drives. The scan runs on your computer and nothing is uploaded.</p>
 <div class="crow"><button onclick="startScan('quick')">Quick scan</button><button class="g" onclick="startScan('full')">Full scan (all drives)</button><button class="g" onclick="scanFolder()">Choose folder…</button></div>
 <small class="mut" id="sst">Quick scan checks Downloads, Desktop, Documents, Videos and your Save to folder.</small><div id="slist" class="list" style="max-height:340px"></div>`;
 $('#slist').onclick=async e=>{const b=e.target.closest('button[data-a]');if(!b)return;const row=b.closest('.srow'),p=row.dataset.p,a=b.dataset.a;
  if(a=='show')post('/api/reveal',{path:p});
  if(a=='copy'){try{await navigator.clipboard.writeText(p)}catch(e){}b.textContent='Copied';setTimeout(()=>b.textContent='Copy path',1200)}
  if(a=='hash'){const hs=row.querySelector('.hs');hs.textContent='Hashing…';const r=await post('/api/hash',{path:p});if(r.error){hs.textContent=r.error;return}
   const t=setInterval(async()=>{const x=await api('/api/hash?id='+r.hash);hs.textContent=x.error?x.error:x.sha256?'SHA-256: '+x.sha256:`Hashing… ${x.total?Math.floor(x.done*100/x.total):0}%`;if(x.error||x.sha256)clearInterval(t)},500)}}}
async function startScan(mode,path){stopScan();scanRows=[];scanSince=0;$('#slist').innerHTML='';$('#sst').textContent='Starting…';
 const r=await post('/api/scan',{mode,path,dest:$('#dest').value});if(r.error){$('#sst').textContent=r.error;return}scanId=r.scan;pollScan()}
async function scanFolder(){const r=await api('/api/pick',{headers:H});if(r.path)startScan('folder',r.path)}
function addRows(a){$('#slist').insertAdjacentHTML('beforeend',a.map(f=>`<div class="srow" data-p="${esc(f.path)}"><div class="sinfo"><b>${esc(f.name)}</b><small class="mut sp">${esc(f.path)}</small><small class="mut">${human(f.size)} · ${new Date(f.mtime*1000).toLocaleDateString()}</small><small class="hs"></small></div><div class="sbtn"><button class="g" data-a="show">Show</button><button class="g" data-a="hash">SHA-256</button><button class="g" data-a="copy">Copy path</button></div></div>`).join(''))}
async function pollScan(){const id=scanId;if(!id)return;let r;try{r=await api(`/api/scan?id=${id}&since=${scanSince}`)}catch(e){return}if(id!==scanId)return;
 scanSince+=r.found.length;scanRows.push(...r.found);addRows(r.found);
 $('#sst').textContent=(r.running?`Scanning… ${r.dirs.toLocaleString()} folders · `:`Done · ${r.dirs.toLocaleString()} folders · `)+`${scanRows.length} ISO${scanRows.length==1?'':'s'} found`+(r.capped?' (stopped at 1000)':'')+(r.running&&r.current?' · '+r.current:'')+(r.error?' · '+r.error:'');
 if(r.running)scanTimer=setTimeout(pollScan,400);else{scanRows.sort((a,b)=>b.mtime-a.mtime);$('#slist').innerHTML=scanRows.length?'':'<div class="row mut">No ISO files found.</div>';addRows(scanRows)}}
function stopScan(){clearTimeout(scanTimer);if(scanId)post('/api/scan/cancel',{id:scanId}).catch(()=>{});scanId=null}
function visible(){const q=$('#q').value.trim().toLowerCase();return D.catalog.filter(e=>q?(e.name+' '+e.cat+' '+e.desc).toLowerCase().includes(q):(cat=='All'||e.cat==cat))}
function render(){$('#tabs').innerHTML=CATS.map(c=>`<button class="tab ${c==cat?'on':''}" onclick="cat='${c}';render()">${c}</button>`).join('');
 const L=visible();
 $('#grid').innerHTML=L.length?L.map(e=>`<div class="card" onclick="show('${e.id}')">${ico(e)}<b>${e.name}</b><small>${e.cat}${e.variants?' · '+e.variants.length+' editions':''}</small></div>`).join(''):'<p class="mut">No matches. Try another word.</p>'}
function closeM(){$('#m').style.display='none';cur=null;stopScan()}
function show(id,rand){cur=D.catalog.find(e=>e.id==id);$('#m').style.display='grid';
 $('#mc').innerHTML=`<div class="top">${ico(cur)}<div><h2>${cur.name}</h2><small>${cur.cat}</small></div>${rand?'<button class="g" style="margin-left:auto" onclick="randomOS()">Roll again</button>':''}<button class="x" onclick="closeM()">×</button></div>
 <p id="ex" style="margin:0;line-height:1.5">${cur.desc}</p><div class="shots" id="shots"></div><small class="mut">Images: Wikipedia / Wikimedia Commons</small><div id="act"></div>`;
 acts();shots()}
function acts(){const e=cur,old=$('#var')?$('#var').value:null;$('#act').innerHTML=e.type=='page'?`<a class="btn" target="_blank" rel="noopener" href="${e.url}">Open official download page</a>`
 :e.type=='dir'?`${e.variants?`<label class="mut">Edition </label><select id="var">${e.variants.map((v,i)=>`<option value="${i}">${esc(v.label)}</option>`).join('')}</select> `:''}<button onclick="dl({id:'${e.id}',v:+($('#var')?$('#var').value:0)})">Download latest ISO</button> <small>→ ${esc($('#dest').value)}</small>`
 :`<button onclick="iaSearch()">Browse Internet Archive images</button> <small>→ ${esc($('#dest').value)}</small>`;
 if(old!==null&&$('#var'))$('#var').value=old}
async function shots(){const c=cur,w=encodeURIComponent(c.wiki||c.name);
 try{const s=await api(`https://en.wikipedia.org/api/rest_v1/page/summary/${w}`);if(c!==cur)return;
  if(s.extract)$('#ex').textContent=s.extract.length>420?s.extract.slice(0,420)+'…':s.extract;
  let im=s.thumbnail?[s.thumbnail.source]:[];
  try{const m=await api(`https://en.wikipedia.org/api/rest_v1/page/media-list/${w}`);
   im=im.concat(m.items.filter(i=>i.type=='image'&&i.srcset&&!/\.svg/i.test(i.title)).slice(0,6).map(i=>'https:'+i.srcset[0].src))}catch(e){}
  if(c===cur)$('#shots').innerHTML=[...new Set(im)].slice(0,6).map(u=>`<img src="${u}" loading="lazy" onerror="this.remove()">`).join('')}catch(e){}}
async function iaSearch(){$('#act').textContent='Searching…';const r=await api('/api/ia/search?id='+cur.id);
 $('#act').innerHTML=r.error?esc(r.error):`<div class="list">${r.items.map(i=>`<div class="row" data-id="${esc(i.identifier)}" onclick="iaFiles(this.dataset.id)">${esc(i.title||i.identifier)}<small>${i.downloads||0} dl</small></div>`).join('')}</div><div id="files" style="margin-top:10px"></div>`}
async function iaFiles(id){ident=id;$('#files').textContent='Loading…';const r=await api('/api/ia/files?id='+encodeURIComponent(id));F=r.files||[];
 $('#files').innerHTML=r.error?esc(r.error):F.length?`<div class="list">${F.map((f,i)=>`<div class="row" onclick="dl({ia:ident,name:F[${i}].name,md5:F[${i}].md5})">${esc(f.name)}<small>${(f.size>>20)} MB · download</small></div>`).join('')}</div>`:'No image files in this item.'}
async function dl(b){b.dest=$('#dest').value;const r=await api('/api/dl',{method:'POST',headers:H,body:JSON.stringify(b)});if(r.error)alert(r.error);else closeM()}
let lastJobs='';
async function poll(){const j=await api('/api/jobs');const h=Object.entries(j).slice(-3).map(([id,x])=>`<div class="job ${x.status||''}"><span>${esc(x.name)}</span><div class="pb"><i style="width:${x.total?Math.min(100,x.done*100/x.total):0}%"></i></div><small>${esc(x.msg)}</small>${x.status=='failed'||x.status=='bad'?`<button onclick="jobAct('retry','${id}')">Retry</button>`:x.status=='ok'||x.status=='saved'?`<button class="g" onclick="jobAct('open','${id}')">Open folder</button>`:'<span></span>'}</div>`).join('');
 if(h!==lastJobs){lastJobs=h;$('#jobs').innerHTML=h}}
async function jobAct(a,id){const r=await api('/api/'+a,{method:'POST',headers:H,body:JSON.stringify({job:id})});if(r.error)alert(r.error)}
async function checkUpdate(){try{const r=await api('https://api.github.com/repos/'+D.repo+'/releases/latest');
 const n=s=>(String(s||'').match(/\d+/g)||[]).slice(0,3).map(Number),a=n(r.tag_name),b=n(D.version);let newer=false;
 for(let i=0;i<3;i++){const x=a[i]||0,y=b[i]||0;if(x!=y){newer=x>y;break}}
 if(newer&&r.html_url){const u=$('#upd');u.innerHTML=`<span>A new version is available: <b>${esc(r.tag_name)}</b> (you have v${esc(D.version)}).</span><a href="${esc(r.html_url)}" target="_blank" rel="noopener">Open the Releases page</a><button id="updx" title="Dismiss">\u00d7</button>`;u.hidden=false;$('#updx').onclick=()=>u.hidden=true}}catch(e){}}
addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;
 if(e.key==='Escape'){if(!$('#cust').hidden)$('#cust').hidden=true;else if($('#m').style.display=='grid')closeM();else if($('#q').value){$('#q').value='';render()}return}
 const t=e.target.tagName;if(t==='INPUT'||t==='SELECT'||t==='TEXTAREA'||$('#m').style.display=='grid')return;
 if(e.key==='/'||e.key.length===1){$('#q').focus();if(e.key==='/')e.preventDefault()}});
// ---- background music: your own audio file (played locally, never uploaded) ----
var MUSIC_URL="/music",au=document.getElementById('au'),mpOn=false,loaded=false,g=function(i){return document.getElementById(i)};
function mvol(){return S.vol==null?40:S.vol}
function setMB(){g('music').textContent=mpOn?'\u266A Pause music':'\u266A Play music'}
function setSrc(url,name){au.src=url;loaded=true;g('mname').textContent='\u266A '+name;g('mnote').textContent=''}
function play(){au.volume=mvol()/100;au.play().catch(function(){g('mnote').textContent="Couldn't start playback. Try Choose file."})}
async function autoload(){try{var r=await fetch(MUSIC_URL);var t=r.headers.get('content-type')||'';if(r.ok&&/audio|octet|ogg|mpeg|mp4|wav/.test(t)){setSrc(URL.createObjectURL(await r.blob()),'music file');return true}}catch(e){}return false}
async function music(){var p=g('mp');
  if(mpOn){mpOn=false;au.pause();p.style.display='none';setMB();return}
  mpOn=true;p.style.display='block';setMB();
  if(!loaded&&!(await autoload())){g('mnote').textContent='Pick an audio file from your computer (it stays on your device).';g('mfile').click();return}
  play()}
g('mfile').onchange=function(){var f=this.files[0];if(!f)return;setSrc(URL.createObjectURL(f),f.name);if(mpOn)play()};
g('mpick').onclick=function(){g('mfile').click()};
g('music').onclick=music;g('vol').value=mvol();
g('vol').oninput=function(){sset({vol:+this.value});au.volume=this.value/100};
init();
</script></html>"""

if __name__ == "__main__":
    try:  # a fixed port keeps the browser's saved state stable between launches
        srv = ThreadingHTTPServer(("127.0.0.1", 47615), H)
    except OSError:
        srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    url = f"http://127.0.0.1:{srv.server_port}/"
    if sys.stdout:
        print("ISO Grabber running at", url, "(Ctrl+C to quit)")

    def watchdog():  # quit shortly after the browser tab is closed (and no download is running)
        while True:
            time.sleep(10)
            busy = (any(j.get("run") for j in JOBS.values()) or any(s["running"] for s in SCANS.values())
                    or any(h["running"] for h in HASHES.values()))
            if time.time() - LAST[0] > 120 and not busy:
                os._exit(0)
    threading.Thread(target=watchdog, daemon=True).start()
    webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
