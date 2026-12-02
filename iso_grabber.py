#!/usr/bin/env python3
"""ISO Grabber v1.0.2 - run: python iso_grabber.py  (Python 3.8+, no packages needed)
Opens a local launcher in your browser. Icons/screenshots load live from
Simple Icons and Wikipedia; downloads come from official mirrors or Internet Archive."""
import hashlib, http.client, json, os, re, shutil, subprocess, sys, threading, time, uuid, webbrowser
import urllib.error, urllib.parse, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "1.0.2"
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
                                 "version": VERSION, "repo": REPO})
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
            if self.headers.get("X-ISO") != "1" or self.path not in ("/api/dl", "/api/retry", "/api/open"):
                return self.out({}, 403)
            b = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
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
</style>
<header><h1><img src="data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxMDI0IDEwMjQiPjxkZWZzPjxsaW5lYXJHcmFkaWVudCBpZD0iYiIgeDE9IjAiIHkxPSIwIiB4Mj0iMSIgeTI9IjEiPjxzdG9wIG9mZnNldD0iMCIgc3RvcC1jb2xvcj0iIzZjOGNmZiIvPjxzdG9wIG9mZnNldD0iMSIgc3RvcC1jb2xvcj0iIzJiMmQ3YSIvPjwvbGluZWFyR3JhZGllbnQ+PGxpbmVhckdyYWRpZW50IGlkPSJkIiB4MT0iMCIgeTE9IjAiIHgyPSIwIiB5Mj0iMSI+PHN0b3Agb2Zmc2V0PSIwIiBzdG9wLWNvbG9yPSIjZmZmIi8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjZGZlNWZmIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PHJlY3Qgd2lkdGg9IjEwMjQiIGhlaWdodD0iMTAyNCIgcng9IjIzMCIgZmlsbD0idXJsKCNiKSIvPjxjaXJjbGUgY3g9IjUxMiIgY3k9IjUxMiIgcj0iMzMwIiBmaWxsPSJ1cmwoI2QpIi8+PGNpcmNsZSBjeD0iNTEyIiBjeT0iNTEyIiByPSIyNTAiIGZpbGw9Im5vbmUiIHN0cm9rZT0iI2M5ZDNmZiIgc3Ryb2tlLXdpZHRoPSIxMiIvPjxwYXRoIGQ9Ik00ODAgMzE4SDU0NFY1MDhINjUyTDUxMiA2NzIgMzcyIDUwOEg0ODBaIiBmaWxsPSIjNGM2ZmZmIiBzdHJva2U9IiM0YzZmZmYiIHN0cm9rZS13aWR0aD0iMzYiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz48L3N2Zz4=" width="30" height="30" alt="" style="vertical-align:-7px;margin-right:9px">ISO <span>Grabber</span></h1>
<div class="dest">Save to<input id="dest"><button class="g" id="pick">Browse…</button></div><button class="g" id="music">♪ Play music</button><button class="g" id="theme"></button></header>
<div id="upd" hidden></div><div style="padding:16px 28px 0"><input id="q" placeholder="Search distros... (just start typing)" autocomplete="off" style="width:100%;max-width:440px"></div><div id="tabs"></div><div class="grid" id="grid"></div>
<div id="m" onclick="if(event.target==this)closeM()"><div class="m" id="mc"></div></div><div id="jobs"></div><div id="mp" style="display:none"><div class="mrow"><b id="mname">♪ No track loaded</b></div><div class="mrow"><span>Volume</span><input id="vol" type="range" min="0" max="100"><button class="g tbtn" id="mpick" style="padding:4px 10px;font-size:12px">Choose file…</button></div><input id="mfile" type="file" accept="audio/*" hidden><small id="mnote"></small><audio id="au" loop preload="none"></audio></div>
<script>
const $=s=>document.querySelector(s),api=(p,o)=>fetch(p,o).then(r=>r.json()),H={'X-ISO':'1','Content-Type':'application/json'};
const CATS=['All','Linux','Gaming','Security','Server / BSD','Windows','Modified','Retro (IA)'];
const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let D,cat='All',cur,F=[],ident='',theme=localStorage.theme||(matchMedia('(prefers-color-scheme: light)').matches?'light':'dark');
const ico=e=>`<div class="ico">${e.icon?`<img src="https://cdn.simpleicons.org/${e.icon}${theme=='dark'?'/white':''}" alt="" onerror="this.parentNode.textContent='${e.name[0]}'">`:e.name[0]}</div>`;
async function init(){D=await api('/api/catalog');$('#dest').value=localStorage.dest||D.dest;
 $('#dest').onchange=()=>localStorage.dest=$('#dest').value;
 $('#pick').onclick=async()=>{const r=await api('/api/pick',{headers:H});if(r.path){$('#dest').value=r.path;localStorage.dest=r.path;if(cur)acts()}};
 $('#theme').onclick=()=>setTheme(theme=='dark'?'light':'dark');setTheme(theme);setInterval(poll,800);$('#q').oninput=render;checkUpdate()}
function setTheme(t){theme=t;localStorage.theme=t;document.documentElement.dataset.theme=t;$('#theme').textContent=t=='dark'?'Light mode':'Dark mode';if(D){render();if(cur&&$('.top .ico'))$('.top .ico').outerHTML=ico(cur)}}
function render(){$('#tabs').innerHTML=CATS.map(c=>`<button class="tab ${c==cat?'on':''}" onclick="cat='${c}';render()">${c}</button>`).join('');
 const q=$('#q').value.trim().toLowerCase(),L=D.catalog.filter(e=>q?(e.name+' '+e.cat+' '+e.desc).toLowerCase().includes(q):(cat=='All'||e.cat==cat));
 $('#grid').innerHTML=L.length?L.map(e=>`<div class="card" onclick="show('${e.id}')">${ico(e)}<b>${e.name}</b><small>${e.cat}${e.variants?' · '+e.variants.length+' editions':''}</small></div>`).join(''):'<p class="mut">No matches. Try another word.</p>'}
function closeM(){$('#m').style.display='none';cur=null}
function show(id){cur=D.catalog.find(e=>e.id==id);$('#m').style.display='grid';
 $('#mc').innerHTML=`<div class="top">${ico(cur)}<div><h2>${cur.name}</h2><small>${cur.cat}</small></div><button class="x" onclick="closeM()">×</button></div>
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
 if(e.key==='Escape'){if($('#m').style.display=='grid')closeM();else if($('#q').value){$('#q').value='';render()}return}
 const t=e.target.tagName;if(t==='INPUT'||t==='SELECT'||t==='TEXTAREA'||$('#m').style.display=='grid')return;
 if(e.key==='/'||e.key.length===1){$('#q').focus();if(e.key==='/')e.preventDefault()}});
// ---- background music: your own audio file (played locally, never uploaded) ----
var MUSIC_URL="/music",au=document.getElementById('au'),mpOn=false,loaded=false,g=function(i){return document.getElementById(i)};
function mvol(){var v=40;try{v=+(localStorage.vol||40)}catch(e){}return v}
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
g('vol').oninput=function(){try{localStorage.vol=this.value}catch(e){}au.volume=this.value/100};
init();
</script></html>"""

if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    url = f"http://127.0.0.1:{srv.server_port}/"
    if sys.stdout:
        print("ISO Grabber running at", url, "(Ctrl+C to quit)")

    def watchdog():  # quit shortly after the browser tab is closed (and no download is running)
        while True:
            time.sleep(10)
            if time.time() - LAST[0] > 120 and not any(j.get("run") for j in JOBS.values()):
                os._exit(0)
    threading.Thread(target=watchdog, daemon=True).start()
    webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
