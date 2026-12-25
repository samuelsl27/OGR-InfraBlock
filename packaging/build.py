# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Freeze OGR InfraBlock with PyInstaller, check it and build its installers (spec 016).

    python packaging/build.py                     # freeze, self-test and the installers of this system
    python packaging/build.py --check-tag v0.1.0   # the tag names the package's version (RF-2)
    python packaging/build.py --installers-only   # rebuild the installers from the staged program

One folder per program (PyInstaller's ``onedir``): Qt and PySide6 stay as
replaceable shared libraries (LGPL-3). The check runs the executable from a
temporary folder outside the source tree, without PYTHONPATH or PYTHONHOME,
so it cannot fall back on the sources: it must say it is frozen and pass
``--self-test`` (RF-15). Installers only, nothing portable (RF-1), into
``build/release/``:

* Windows: ``OGR-InfraBlock-<v>-windows-x64-setup.exe`` (Inno Setup 6) and
  ``OGR-InfraBlock-<v>-windows-x64.msi`` (WiX Toolset 7);
* macOS: ``OGR-InfraBlock-<v>-macos-arm64.pkg`` (``pkgbuild`` and ``productbuild``);
* Linux: ``ogr-infrablock_<v>_amd64.deb`` (``dpkg-deb``) and
  ``ogr-infrablock-<v>-1.x86_64.rpm`` (``rpmbuild``).

Each one installs LICENSE, THIRD-PARTY-NOTICES.md and README.txt with the
program (RF-17). The tools are build tools, not dependencies of the program;
PyInstaller is the ``build`` extra of pyproject.toml. As OGR Slip2D's (its spec
011), with the frozen 3D views of OGR SupraBlock's (its spec 021).
"""
from __future__ import annotations

import argparse
import json
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
import tomllib
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGING = ROOT / "packaging"
WORK = ROOT / "build" / "freeze"
DIST = WORK / "dist"
RELEASE = ROOT / "build" / "release"
APP_NAME = "OGR InfraBlock"
LINUX_NAME = "ogr-infrablock"
REPOSITORY = "https://github.com/samuelsl27/OGR-InfraBlock"
PUBLISHER = "Samuel Sáez López (UPCT)"
SUMMARY = "Stability of rock wedges around underground excavations"
BUNDLE_ID = "org.opengeorock.infrablock"
UTI = "org.opengeorock.infrablock.project"
#: Qt 6.12, the newest requirement of the libraries bundled (its wheels are macosx_14_0)
MACOS_MINIMUM = "14.0"
MIME_TYPE = "application/x-ogr-infrablock"
ICON_DIR = ROOT / "ogr_infrablock" / "gui" / "icons" / "app"
ICNS = PACKAGING / "macos" / "ogr-infrablock.icns"
WINDOWS = PACKAGING / "windows"
MACOS = PACKAGING / "macos"
LINUX = PACKAGING / "linux"
TOOLS = ROOT / "build" / "tools"
#: the sizes of the icon that hicolor knows (freedesktop icon theme spec)
HICOLOR_SIZES = (16, 24, 32, 48, 64, 96, 128, 256, 512)
#: what Qt needs from the system outside the program folder (spec 016 RF-7)
DEB_DEPENDS = ("libegl1, libgl1, libxkbcommon-x11-0, libxcb-cursor0, libxcb-icccm4, libxcb-image0, "
               "libxcb-keysyms1, libxcb-randr0, libxcb-render-util0, libxcb-shape0, libxcb-xinerama0, "
               "libxcb-xkb1, libfontconfig1, libdbus-1-3, shared-mime-info, desktop-file-utils")
#: by library name, so that Fedora and openSUSE resolve them each with their own packages
RPM_REQUIRES = ("libEGL.so.1()(64bit)", "libGL.so.1()(64bit)", "libxkbcommon-x11.so.0()(64bit)",
                "libxcb-cursor.so.0()(64bit)", "libxcb-icccm.so.4()(64bit)", "libxcb-image.so.0()(64bit)",
                "libxcb-keysyms.so.1()(64bit)", "libxcb-render-util.so.0()(64bit)",
                "libfontconfig.so.1()(64bit)", "libdbus-1.so.3()(64bit)", "shared-mime-info",
                "desktop-file-utils")


def _pyproject() -> dict:
    return tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))


def version() -> str:
    """``ogr_infrablock.__version__``, read from its file: the package takes it from there (spec 001)."""
    found = _module_version(ROOT / "ogr_infrablock" / "__init__.py")
    if not found:
        raise SystemExit("ogr_infrablock/__init__.py declares no __version__")
    return found


def _system(platform: str | None = None) -> str:
    platform = platform or sys.platform
    return "linux" if platform.startswith("linux") else platform


def package_data_files() -> list[tuple[Path, str]]:
    """Every file of ``[tool.setuptools.package-data]``, with the folder it goes to inside the executable."""
    found: dict[Path, str] = {}
    for package, patterns in _pyproject()["tool"]["setuptools"]["package-data"].items():
        base = ROOT / package
        for pattern in patterns:
            for path in sorted(base.glob(pattern)):
                if path.is_file():
                    found[path] = path.parent.relative_to(ROOT).as_posix()
    return sorted(found.items())


def exe_name(platform: str | None = None) -> str:
    """``OGR InfraBlock`` on Windows and macOS; ``ogr-infrablock`` on Linux, where names with spaces are awkward."""
    return LINUX_NAME if _system(platform) == "linux" else APP_NAME


def installer_names(version_: str, platform: str | None = None) -> list[str]:
    """The installers of one system, by RF-1's names."""
    system = _system(platform)
    if system == "win32":
        stem = f"OGR-InfraBlock-{version_}-windows-x64"
        return [f"{stem}-setup.exe", f"{stem}.msi"]
    if system == "darwin":
        return [f"OGR-InfraBlock-{version_}-macos-arm64.pkg"]
    return [f"{LINUX_NAME}_{version_}_amd64.deb", f"{LINUX_NAME}-{version_}-1.x86_64.rpm"]


def _module_version(path: Path) -> str | None:
    text = path.read_text(encoding="utf-8")
    return next((line.split("=", 1)[1].strip().strip("\"'") for line in text.splitlines()
                 if line.startswith("__version__")), None)


def check_tag(tag: str) -> str | None:
    """None when ``tag`` is ``v`` + the version of the package; else why not (RF-2)."""
    declared = version()
    if tag != f"v{declared}":
        return f"the tag {tag!r} is not v{declared}, the version of the package"
    return None


# ------------------------------------------------------------------ freeze


def freeze() -> Path:
    """Run PyInstaller; return the program folder (Windows, Linux) or the .app (macOS)."""
    system = _system()
    WORK.mkdir(parents=True, exist_ok=True)
    icon = {"win32": ICON_DIR / "ogr-infrablock.ico", "darwin": ICNS, "linux": None}[system]
    env = {**os.environ, "OGR_INFRABLOCK_ICON": str(icon) if icon else ""}
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean",
                    "--workpath", str(WORK / "work"), "--distpath", str(DIST),
                    str(PACKAGING / "ogr-infrablock.spec")], cwd=ROOT, env=env, check=True)
    return DIST / (f"{APP_NAME}.app" if system == "darwin" else exe_name())


def executable(bundle: Path) -> Path:
    system = _system()
    if system == "darwin":
        return bundle / "Contents" / "MacOS" / APP_NAME
    return bundle / (f"{APP_NAME}.exe" if system == "win32" else exe_name())


def self_test(program: Path) -> dict:
    """Run ``--self-test`` outside the source tree and return the report; raise if it does not pass."""
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
    env["QT_QPA_PLATFORM"] = "offscreen"
    with tempfile.TemporaryDirectory(prefix="ogr-infrablock-freeze-check-") as folder:
        report_path = Path(folder) / "report.json"
        done = subprocess.run([str(program), "--self-test", str(report_path)], cwd=folder, env=env,
                              capture_output=True, text=True, timeout=900)
        if not report_path.is_file():
            raise SystemExit(f"self-test wrote no report (exit {done.returncode}):\n{done.stdout}\n{done.stderr}")
        report = json.loads(report_path.read_text(encoding="utf-8"))
    for check in report["checks"]:
        print(f"  {'ok  ' if check['ok'] else 'FAIL'} {check['name']}: {check['detail']}")
    if done.returncode != 0 or not report["ok"]:
        raise SystemExit(f"self-test FAILED (exit {done.returncode})\n{json.dumps(report, indent=2)}")
    if not report["frozen"]:
        raise SystemExit("self-test passed, but not in a frozen program: it ran from the sources")
    if report["version"] != version():
        raise SystemExit(f"the executable says version {report['version']}, the package {version()}")
    return report


def _documents(folder: Path, version_: str) -> None:
    """LICENSE, the notices of the bundled libraries and README.txt (RF-17)."""
    folder.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / "LICENSE", folder / "LICENSE.txt")
    shutil.copy(PACKAGING / "THIRD-PARTY-NOTICES.md", folder / "THIRD-PARTY-NOTICES.md")
    readme = (PACKAGING / "README.txt").read_text(encoding="utf-8")
    readme = readme.replace("{version}", version_).replace("{repository}", REPOSITORY)
    (folder / "README.txt").write_text(readme, encoding="utf-8",
                                       newline="\r\n" if _system() == "win32" else "\n")


def stage(bundle: Path) -> Path:
    """The program as the installers take it: on Windows the folder with the documents next to the
    executable; on macOS the .app with them in its Resources; on Linux the folder alone."""
    version_ = version()
    out = WORK / "stage" / ("app" if _system() == "darwin" else "program")
    shutil.rmtree(out.parent, ignore_errors=True)
    out.parent.mkdir(parents=True)
    if _system() == "darwin":
        app = out / bundle.name
        shutil.copytree(bundle, app, symlinks=True)
        resources = app / "Contents" / "Resources"
        _documents(resources, version_)
        shutil.copy(MACOS / "uninstall.sh", resources / "uninstall.sh")
        os.chmod(resources / "uninstall.sh", 0o755)
        # the signature PyInstaller put (ad hoc: nobody's identity) seals the files of the app: with files
        # added after it, macOS finds it broken, so it is made again over the app as it is installed
        subprocess.run(["codesign", "--force", "--deep", "--sign", "-", str(app)], check=True)
        subprocess.run(["codesign", "--verify", "--deep", "--strict", str(app)], check=True)
        return out
    shutil.copytree(bundle, out, symlinks=True)
    if _system() == "win32":
        _documents(out, version_)
    return out


def staged() -> Path:
    out = WORK / "stage" / ("app" if _system() == "darwin" else "program")
    if not out.is_dir():
        raise SystemExit(f"no staged program in {out}: run packaging/build.py first")
    return out


def require_tool(name: str, places: list[Path], how: str) -> Path:
    """The first of ``places`` that exists, else ``name`` on the PATH; stop the build saying ``how`` if neither."""
    for place in places:
        if place.is_file():
            return place
    found = shutil.which(name)
    if found:
        return Path(found)
    raise SystemExit(f"{name} not found (looked on the PATH and in {', '.join(str(p) for p in places)}): {how}")


# ------------------------------------------------------------------ Windows


def _iscc() -> Path:
    # where its installer puts it: for the current user, or for all users (32 or 64-bit Program Files)
    bases = [(os.environ.get("LOCALAPPDATA"), "Programs"), (os.environ.get("ProgramFiles(x86)"), ""),
             (os.environ.get("ProgramFiles"), "")]
    places = [Path(folder) / sub / "Inno Setup 6" / "ISCC.exe" for folder, sub in bases if folder]
    return require_tool("ISCC", places, "install Inno Setup 6 (https://jrsoftware.org/isdl.php, "
                        "or: winget install JRSoftware.InnoSetup)")


def _windows_module(name: str):
    """A helper module of packaging/windows (msi_tools, branding)."""
    sys.path.insert(0, str(WINDOWS))
    try:
        return __import__(name)
    finally:
        sys.path.remove(str(WINDOWS))


def wizard_images() -> dict:
    """The OGR InfraBlock icon for both Windows wizards, drawn now from the program icon (RF-3)."""
    return _windows_module("branding").make_images(WORK / "branding")


def build_setup_exe(program: Path, version_: str) -> Path:
    """Inno Setup: the installer with the wizard (RF-4, RF-5, RF-8, RF-11 to RF-14, RF-17)."""
    out = RELEASE / installer_names(version_, "win32")[0]
    out.unlink(missing_ok=True)
    RELEASE.mkdir(parents=True, exist_ok=True)
    images = wizard_images()
    subprocess.run([str(_iscc()), "/Q", f"/DAppVersion={version_}", f"/DSourceDir={program}",
                    f"/DOutputDir={RELEASE}", f"/DOutputName={out.stem}",
                    f"/DIconFile={ICON_DIR / 'ogr-infrablock.ico'}",
                    "/DWizardImages=" + ",".join(str(p) for p in images["inno_side"]),
                    "/DWizardSmallImages=" + ",".join(str(p) for p in images["inno_small"]),
                    str(WINDOWS / "ogr-infrablock.iss")], check=True)
    return out


WIX_VERSION = "7.0.1"  # the CLI and its UI extension must be the same version
WIX_EULA = "wix7"  # its EULA accepted for the suite by the owner on 2026-12-07 (OGR Data, spec 044)
MSI_CULTURES = (("en-US", 1033), ("es-ES", 3082))  # English is the package; Spanish its transform (RF-4)
# A fixed namespace: the ProductCode of a version is always the same, and different for each version.
PRODUCT_CODE_NAMESPACE = uuid.UUID("B108D512-A920-4AB8-B6D7-E2B83B3A399F")
UPGRADE_CODE = "B108D512-A920-4AB8-B6D7-E2B83B3A399F"


def product_code(version_: str) -> str:
    """The ProductCode of a version: the same in both language builds, so the transform holds only texts."""
    return str(uuid.uuid5(PRODUCT_CODE_NAMESPACE, f"OGR InfraBlock {version_}")).upper()


def license_rtf(text: str) -> str:
    """The licence as RTF, for the licence page of the .msi wizard (RF-17)."""

    def escape(line: str) -> str:
        line = line.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
        return "".join(c if ord(c) < 128 else f"\\u{ord(c) if ord(c) < 32768 else ord(c) - 65536}?" for c in line)

    body = "\\par\n".join(escape(line) for line in text.splitlines())
    return "{\\rtf1\\ansi\\ansicpg1252\\deff0{\\fonttbl{\\f0\\fmodern Consolas;}}\\f0\\fs16\n" + body + "\\par\n}\n"


def _wix() -> tuple[Path, dict]:
    """The wix CLI and the environment to run it."""
    home = Path(os.environ.get("USERPROFILE", "~")).expanduser()
    wix = require_tool("wix", [TOOLS / "wix" / "wix.exe", home / ".dotnet" / "tools" / "wix.exe"],
                       f"install WiX Toolset {WIX_VERSION} (dotnet tool install --global wix --version {WIX_VERSION})")
    env = dict(os.environ)
    env["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
    return wix, env


def build_msi(program: Path, version_: str) -> Path:
    """WiX: the Windows Installer package, English with the Spanish transform embedded (RF-4)."""
    msi_tools = _windows_module("msi_tools")
    images = wizard_images()
    wix, env = _wix()
    work = WORK / "msi"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    # the extension cache goes to work/.wix, not to the user's profile
    subprocess.run([str(wix), "extension", "add", "-acceptEula", WIX_EULA, f"WixToolset.UI.wixext/{WIX_VERSION}"],
                   cwd=work, env=env, check=True)
    rtf = work / "LICENSE.rtf"
    rtf.write_text(license_rtf((ROOT / "LICENSE").read_text(encoding="utf-8")), encoding="ascii")
    built = {}
    for culture, language in MSI_CULTURES:
        out = work / f"{culture}.msi"
        subprocess.run([str(wix), "build", "-acceptEula", WIX_EULA, "-nologo", "-arch", "x64",
                        "-ext", f"WixToolset.UI.wixext/{WIX_VERSION}", "-culture", culture,
                        "-loc", str(WINDOWS / f"{culture}.wxl"),
                        "-d", f"AppVersion={version_}", "-d", f"ProductCode={{{product_code(version_)}}}",
                        "-d", f"UpgradeCode={UPGRADE_CODE}",
                        "-d", f"Language={language}", "-d", f"SourceDir={program}",
                        "-d", f"IconFile={ICON_DIR / 'ogr-infrablock.ico'}", "-d", f"LicenseRtf={rtf}",
                        "-d", f"BannerBmp={images['msi_banner']}", "-d", f"DialogBmp={images['msi_dialog']}",
                        "-cabcache", str(work / "cabs"), "-pdbtype", "none",
                        str(WINDOWS / "ogr-infrablock.wxs"), "-o", str(out)], cwd=work, env=env, check=True)
        # WiX's perUserOrMachine scope sets MSIINSTALLPERUSER=1, so a silent install would be
        # per-user; without it, ALLUSERS=2 installs for all users unless MSIINSTALLPERUSER=1 is
        # given, and the wizard's scope dialog sets it when "just for you" is chosen (RF-14)
        msi_tools.remove_property(out, "MSIINSTALLPERUSER")
        built[culture] = out
    msi_tools.embed_language(built["en-US"], built["es-ES"], msi_tools.spanish_lcids())
    out = RELEASE / installer_names(version_, "win32")[1]
    RELEASE.mkdir(parents=True, exist_ok=True)
    shutil.copy(built["en-US"], out)
    return out


# ------------------------------------------------------------------ macOS


def build_pkg(app_root: Path, version_: str) -> Path:
    """The macOS Installer package: welcome, licence, destination, install (RF-6)."""
    work = WORK / "pkg"
    shutil.rmtree(work, ignore_errors=True)
    (work / "resources").mkdir(parents=True)
    # the .app never moves to wherever an older copy was found: always /Applications
    components = work / "components.plist"
    subprocess.run(["pkgbuild", "--analyze", "--root", str(app_root), str(components)], check=True)
    with components.open("rb") as handle:
        entries = plistlib.load(handle)
    for entry in entries:
        entry["BundleIsRelocatable"] = False
        entry["BundleIsVersionChecked"] = False
    with components.open("wb") as handle:
        plistlib.dump(entries, handle)
    component = work / "ogr-infrablock-app.pkg"
    subprocess.run(["pkgbuild", "--root", str(app_root), "--component-plist", str(components),
                    "--identifier", BUNDLE_ID, "--version", version_, "--install-location", "/Applications",
                    str(component)], check=True)
    resources = work / "resources"
    shutil.copy(ROOT / "LICENSE", resources / "LICENSE.txt")
    welcome = (MACOS / "welcome.html").read_text(encoding="utf-8").replace("{version}", version_)
    (resources / "welcome.html").write_text(welcome, encoding="utf-8")
    shutil.copy(ICON_DIR / "ogr-infrablock-256.png", resources / "background.png")
    distribution = (MACOS / "distribution.xml").read_text(encoding="utf-8").replace("{version}", version_)
    distribution = distribution.replace("{minimum}", MACOS_MINIMUM)
    (work / "distribution.xml").write_text(distribution, encoding="utf-8")
    out = RELEASE / installer_names(version_, "darwin")[0]
    RELEASE.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    subprocess.run(["productbuild", "--distribution", str(work / "distribution.xml"),
                    "--resources", str(resources), "--package-path", str(work), str(out)], check=True)
    return out


# ------------------------------------------------------------------ Linux


def linux_tree(program: Path, version_: str) -> Path:
    """The file tree both Linux packages install (RF-7, RF-8, RF-17)."""
    tree = WORK / "linux-root"
    shutil.rmtree(tree, ignore_errors=True)
    opt = tree / "opt" / LINUX_NAME
    shutil.copytree(program, opt, symlinks=True)
    (tree / "usr" / "bin").mkdir(parents=True)
    (tree / "usr" / "bin" / LINUX_NAME).symlink_to(f"/opt/{LINUX_NAME}/{LINUX_NAME}")
    share = tree / "usr" / "share"
    (share / "applications").mkdir(parents=True)
    shutil.copy(LINUX / f"{BUNDLE_ID}.desktop", share / "applications" / f"{BUNDLE_ID}.desktop")
    (share / "mime" / "packages").mkdir(parents=True)
    shutil.copy(LINUX / f"{LINUX_NAME}.xml", share / "mime" / "packages" / f"{LINUX_NAME}.xml")
    for size in HICOLOR_SIZES:
        png = ICON_DIR / f"ogr-infrablock-{size}.png"
        for kind, name in (("apps", LINUX_NAME), ("mimetypes", MIME_TYPE.replace("/", "-"))):
            folder = share / "icons" / "hicolor" / f"{size}x{size}" / kind
            folder.mkdir(parents=True, exist_ok=True)
            shutil.copy(png, folder / f"{name}.png")
    # next to the program, as on Windows, where every install keeps them: rpm flags everything
    # under /usr/share/doc as documentation, which an install with tsflags=nodocs (minimal images,
    # containers) leaves out, and the licence must travel with the program (RF-17). The copy in
    # /usr/share/doc is the distributions' convention
    _documents(opt, version_)
    _documents(share / "doc" / LINUX_NAME, version_)
    for path in tree.rglob("*"):
        if path.is_symlink():
            continue
        if path.is_dir():
            os.chmod(path, 0o755)
        else:
            executable_ = path.stat().st_mode & 0o111 and opt in path.parents
            os.chmod(path, 0o755 if executable_ else 0o644)
    os.chmod(opt / LINUX_NAME, 0o755)
    return tree


def build_deb(tree: Path, version_: str) -> Path:
    work = WORK / "deb"
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(tree, work / "root", symlinks=True)
    control = work / "root" / "DEBIAN"
    control.mkdir()
    size_kb = sum(p.stat().st_size for p in tree.rglob("*") if p.is_file() and not p.is_symlink()) // 1024
    (control / "control").write_text(
        f"Package: {LINUX_NAME}\nVersion: {version_}\nArchitecture: amd64\nSection: science\n"
        f"Priority: optional\nInstalled-Size: {size_kb}\nDepends: {DEB_DEPENDS}\n"
        f"Maintainer: {PUBLISHER} <noreply@opengeorock.org>\nHomepage: {REPOSITORY}\n"
        f"Description: {SUMMARY}\n OGR InfraBlock, of the OpenGeoRock suite: wedges formed by three joint sets\n"
        f" around tunnels and shafts, with their factor of safety, support, water,\n"
        f" in-situ stress, probabilistic analysis and tunnel orientation. Free software\n"
        f" under the AGPL-3.0-or-later.\n", encoding="utf-8")
    for script in ("postinst", "postrm"):
        shutil.copy(LINUX / script, control / script)
        os.chmod(control / script, 0o755)
    out = RELEASE / installer_names(version_, "linux")[0]
    RELEASE.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    subprocess.run(["dpkg-deb", "--build", "--root-owner-group", "-Zxz", str(work / "root"), str(out)], check=True)
    return out


def build_rpm(tree: Path, version_: str) -> Path:
    work = WORK / "rpm"
    shutil.rmtree(work, ignore_errors=True)
    for folder in ("BUILD", "RPMS", "SPECS", "SOURCES", "SRPMS", "BUILDROOT"):
        (work / folder).mkdir(parents=True)
    scripts = {name: (LINUX / name).read_text(encoding="utf-8").split("\n", 1)[1] for name in ("postinst", "postrm")}
    spec = (LINUX / "ogr-infrablock.spec.in").read_text(encoding="utf-8")
    spec = (spec.replace("@VERSION@", version_).replace("@SUMMARY@", SUMMARY).replace("@URL@", REPOSITORY)
            .replace("@REQUIRES@", "\n".join(f"Requires: {r}" for r in RPM_REQUIRES))
            .replace("@TREE@", str(tree)).replace("@POST@", scripts["postinst"])
            .replace("@POSTUN@", scripts["postrm"]))
    spec_file = work / "SPECS" / f"{LINUX_NAME}.spec"
    spec_file.write_text(spec, encoding="utf-8")
    subprocess.run(["rpmbuild", "-bb", "--define", f"_topdir {work}", str(spec_file)], check=True)
    built = next((work / "RPMS" / "x86_64").glob("*.rpm"))
    out = RELEASE / installer_names(version_, "linux")[1]
    RELEASE.mkdir(parents=True, exist_ok=True)
    shutil.copy(built, out)
    return out


# ------------------------------------------------------------------ main


def installers(program: Path) -> list[Path]:
    """The installers of this system, from the staged program."""
    version_ = version()
    system = _system()
    if system == "win32":
        return [build_setup_exe(program, version_), build_msi(program, version_)]
    if system == "darwin":
        return [build_pkg(program, version_)]
    tree = linux_tree(program, version_)
    return [build_deb(tree, version_), build_rpm(tree, version_)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check-tag", metavar="TAG", help="only check that TAG is v + the package version")
    parser.add_argument("--installers-only", action="store_true",
                        help="only build the installers, from the program staged by a previous run")
    options = parser.parse_args(argv)
    if options.check_tag is not None:
        problem = check_tag(options.check_tag)
        print(problem or f"{options.check_tag}: matches the package version")
        return 1 if problem else 0
    if options.installers_only:
        program = staged()
    else:
        bundle = freeze()
        print(f"self-test of {executable(bundle)}")
        self_test(executable(bundle))
        program = stage(bundle)
    outputs = installers(program)
    for out in outputs:
        print(f"{out} ({out.stat().st_size / 2**20:.0f} MB)")
    if os.environ.get("GITHUB_OUTPUT"):  # the workflow uploads these files
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as handle:
            handle.write("installers<<EOF\n" + "\n".join(str(out) for out in outputs) + "\nEOF\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
