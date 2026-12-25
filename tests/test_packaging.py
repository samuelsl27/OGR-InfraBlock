# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López
"""Spec 016: the version, the self-test, the executable and the Windows installers, as declared in their sources.

The executable and the installers themselves are built by ``packaging/build.py`` (which runs the self-test on the
frozen program: RF-15) and installed, checked and uninstalled by ``packaging/check_installers.py`` (RF-16), on the
development PC and in the release workflow; these tests check what the sources declare, the self-test from the
sources, the wizard images and the language transform of the .msi.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from _gui import qapp
from _shared import ROOT

PACKAGING = ROOT / "packaging"
WINDOWS = PACKAGING / "windows"


def _module(name: str, path: Path):
    """A script of packaging/, which is not part of the package."""

    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _build():
    return _module("ogr_infrablock_build", PACKAGING / "build.py")


# ------------------------------------------------------------ RF-2, RF-2: the version and the tag


def test_rf2_the_version_is_written_once_and_the_package_takes_it():
    import ogr_infrablock

    assert ogr_infrablock.__version__ == "0.1.1"
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert "version" not in pyproject["project"] and "version" in pyproject["project"]["dynamic"]
    assert pyproject["tool"]["setuptools"]["dynamic"]["version"] == {"attr": "ogr_infrablock.__version__"}
    assert _build().version() == ogr_infrablock.__version__
    # its notes (RF-2), which the release takes (RF-1)
    notes = ROOT / "docs" / "changelog" / f"CHANGELOG_v{ogr_infrablock.__version__}.md"
    assert notes.is_file() and ogr_infrablock.__version__ in notes.read_text(encoding="utf-8")


def test_rf2_the_tag_must_be_the_package_version():
    build = _build()
    version = build.version()
    assert build.check_tag(f"v{version}") is None
    for wrong in (version, f"v{version}.1", "v0.0.0", f"V{version}"):
        assert wrong in (build.check_tag(wrong) or ""), wrong


def test_rf1_the_installers_of_each_system():
    build = _build()
    assert build.installer_names("0.1.0", "win32") == ["OGR-InfraBlock-0.1.0-windows-x64-setup.exe",
                                                       "OGR-InfraBlock-0.1.0-windows-x64.msi"]
    assert build.installer_names("0.1.0", "darwin") == ["OGR-InfraBlock-0.1.0-macos-arm64.pkg"]
    assert build.installer_names("0.1.0", "linux") == ["ogr-infrablock_0.1.0_amd64.deb",
                                                       "ogr-infrablock-0.1.0-1.x86_64.rpm"]


def test_rf1_rf2_rf16_the_release_workflow_gates():
    """The tag is checked first; every installer is checked on its system before the release is made, with the five."""

    text = (ROOT / ".github" / "workflows" / "release.yml").read_text(encoding="utf-8")
    assert 'tags: ["v*"]' in text and "workflow_dispatch:" in text
    assert "packaging/build.py --check-tag" in text
    assert "check_installers.py --scope machine" in text and "check_installers.py --scope user" in text
    assert "_amd64.deb" in text and ".x86_64.rpm" in text and "runner.os == 'macOS'" in text
    jobs = text.split("\njobs:\n", 1)[1]
    assert jobs.index("needs: check") < jobs.index("needs: build") < jobs.index("needs: [build, check-rpm]")
    release = jobs.split("  release:", 1)[1]
    assert "if: github.ref_type == 'tag'" in release and "-eq 5" in release  # a run by hand publishes nothing
    assert "CHANGELOG_${TAG}.md" in release


# ------------------------------------------------------------ RF-15 to RF-15: the executable and its self-test


def test_rf15_the_self_test_passes_from_the_sources_on_the_command_line():
    """RF-15: ``python -m ogr_infrablock --self-test`` in its own process passes every check, in a folder of its own,
    without touching the preferences (it isolates them)."""

    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-self-test-"))
    try:
        report_path = folder / "informe ñ.json"
        env = {**os.environ, "QT_QPA_PLATFORM": "offscreen"}
        done = subprocess.run([sys.executable, "-m", "ogr_infrablock", "--self-test", str(report_path)],
                              cwd=folder, env=env, capture_output=True, text=True, timeout=600)
        report = json.loads(report_path.read_text(encoding="utf-8"))
        assert done.returncode == 0 and report["ok"], (done.stdout, done.stderr, report)
        assert [c["name"] for c in report["checks"]] == ["wedges", "processes", "project", "icons", "window", "report"]
        assert report["version"] == _build().version() and report["frozen"] is False
        assert "FS = 0.4043" in report["checks"][0]["detail"]
        assert "passed" in done.stdout
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def test_rf15_a_failed_check_is_reported_with_its_reason_and_the_others_still_run():
    from ogr_infrablock.gui import selftest

    def broken() -> str:
        raise AssertionError("FS = 9.99, not 0.4043")

    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-self-test-"))
    kept = selftest.CHECKS
    try:
        qapp()
        selftest.CHECKS = (("broken", broken), ("icons", selftest._check_icons))
        code = selftest.run_self_test(folder / "report.json", isolate_settings=False)
        report = json.loads((folder / "report.json").read_text(encoding="utf-8"))
    finally:
        selftest.CHECKS = kept
        shutil.rmtree(folder, ignore_errors=True)
    assert code == 1 and report["ok"] is False
    assert report["checks"][0]["ok"] is False and "9.99" in report["checks"][0]["detail"]
    assert report["checks"][1]["ok"] is True


def test_rf15_the_executable_takes_the_package_data_the_hidden_modules_and_starts_its_processes():
    build = _build()
    assert build.APP_NAME == "OGR InfraBlock" and build.exe_name("linux") == "ogr-infrablock"
    data = {path.name for path, _ in build.package_data_files()}
    assert {"ogr-infrablock.ico", "ogr-infrablock.svg", "ogr-infrablock-16.png", "ogr-infrablock-512.png"} <= data
    spec = (PACKAGING / "ogr-infrablock.spec").read_text(encoding="utf-8")
    assert "collect_submodules" in spec and '"ogr_coreblock"' in spec  # ogr_coreblock.ui.view3d, imported by name
    assert "icon=ICON" in spec and "console=False" in spec
    launcher = (PACKAGING / "launcher.py").read_text(encoding="utf-8")
    assert launcher.index("multiprocessing.freeze_support()") < launcher.index("main()")
    # the self-test option is taken before the single instance: it never goes to an open program
    main = (ROOT / "ogr_infrablock" / "__main__.py").read_text(encoding="utf-8")
    assert main.index('"--self-test"') < main.index("single_instance.forward")


def test_rf15_rf16_a_missing_tool_says_what_to_install():
    build = _build()
    try:
        build.require_tool("no-such-tool-016", [Path(tempfile.gettempdir()) / "no-such-tool-016.exe"],
                           "install it from X")
    except SystemExit as exc:
        assert "no-such-tool-016" in str(exc) and "install it from X" in str(exc)
    else:
        raise AssertionError("a missing tool must stop the build")


def test_rf17_the_documents_next_to_the_program():
    """RF-17: the licence, the notices of the bundled libraries and the README with the version and its source."""

    build = _build()
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-documents-"))
    try:
        build._documents(folder, "0.1.0")
        assert (folder / "LICENSE.txt").read_text(encoding="utf-8").startswith(
            (ROOT / "LICENSE").read_text(encoding="utf-8")[:60])
        readme = (folder / "README.txt").read_text(encoding="utf-8")
        assert "{" not in readme and "OGR InfraBlock 0.1.0" in readme
        assert "https://github.com/samuelsl27/OGR-InfraBlock/tree/v0.1.0" in readme
        assert "OGR-InfraBlock-0.1.0-windows-x64-setup.exe" in readme and "SmartScreen" in readme
        notices = (folder / "THIRD-PARTY-NOTICES.md").read_text(encoding="utf-8")
        for library in ("Qt 6", "PySide6", "VTK", "PyVista", "NumPy", "SciPy", "Matplotlib", "OGR-CoreBlock",
                        "OGR-GUI", "Inno Setup", "WiX"):
            assert library in notices, library
    finally:
        shutil.rmtree(folder, ignore_errors=True)


# ------------------------------------------------------------ RF-5 to RF-12: the Inno Setup script (.exe)


def _iss_text() -> str:
    raw = (WINDOWS / "ogr-infrablock.iss").read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")  # UTF-8 with its mark: Inno reads the accents right only so
    return raw.decode("utf-8-sig")


def _iss() -> dict[str, list[str]]:
    """Sections of the Inno Setup script, each a list of its non-comment lines."""

    sections: dict[str, list[str]] = {}
    current = ""
    for raw in _iss_text().splitlines():
        line = raw.strip()
        if not line or line.startswith(";") or line.startswith("//"):
            continue
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1]
            sections.setdefault(current, [])
        else:
            sections.setdefault(current, []).append(line)
    return sections


def _setup() -> dict[str, str]:
    return dict(line.split("=", 1) for line in _iss()["Setup"])


def test_rf5_rf14_inno_asks_all_users_or_only_me_and_a_silent_install_is_for_all():
    setup = _setup()
    assert setup["PrivilegesRequired"] == "admin"  # the default mode, also of a silent install (RF-14)
    assert {"dialog", "commandline"} <= set(setup["PrivilegesRequiredOverridesAllowed"].split())
    assert setup["DefaultDirName"].startswith("{autopf}")


def test_rf4_inno_takes_the_language_of_windows():
    setup = _setup()
    assert setup["ShowLanguageDialog"] == "no" and setup["LanguageDetectionMethod"] == "uilanguage"
    languages = _iss()["Languages"]
    assert len(languages) == 2 and "Default.isl" in languages[0] and "Spanish.isl" in languages[1]
    messages = _iss()["CustomMessages"]
    for key in ("ProjectFileType", "NewerInstalled"):
        assert any(m.startswith(f"en.{key}=") for m in messages) and any(m.startswith(f"es.{key}=") for m in messages)
    assert "es.ProjectFileType=Proyecto de OGR InfraBlock" in messages


def test_rf5_rf17_inno_shortcuts_and_licence():
    sections = _iss()
    tasks = sections["Tasks"]
    assert len(tasks) == 1 and "desktopicon" in tasks[0] and "unchecked" in tasks[0]
    icons = sections["Icons"]
    assert any(i.startswith('Name: "{autoprograms}') and "Tasks:" not in i for i in icons)
    assert any(i.startswith('Name: "{autodesktop}') and "Tasks: desktopicon" in i for i in icons)
    assert _setup()["LicenseFile"] == r"{#SourceDir}\LICENSE.txt"
    assert any(r"{#SourceDir}\*" in f and "recursesubdirs" in f for f in sections["Files"])


def test_rf8_rf13_inno_links_ogrib_to_the_program_and_removes_it():
    registry = _iss()["Registry"]
    assert all(r.startswith("Root: HKA;") for r in registry)
    by_key = {r.split('Subkey: "', 1)[1].split('"', 1)[0]: r for r in registry}
    assert 'ValueData: "{#ProgId}"' in by_key[r"Software\Classes\.ogrib"]
    assert "uninsdeletevalue" in by_key[r"Software\Classes\.ogrib"]
    assert "uninsdeletekey" in by_key[r"Software\Classes\{#ProgId}"]
    assert r'"""{app}\{#ExeName}"" ""%1"""' in by_key[r"Software\Classes\{#ProgId}\shell\open\command"]
    assert _setup()["ChangesAssociations"] == "yes"
    assert '#define ProgId "OGRInfraBlock.Project"' in _iss_text()
    assert '#define ExeName "OGR InfraBlock.exe"' in _iss_text()


def test_rf11_rf12_inno_replaces_an_older_version_and_refuses_a_newer_one():
    text = _iss_text()
    assert '#define AppGuid "41AC819B-6DE1-4ED3-92BD-7123CD83E95C"' in text
    assert _setup()["AppId"] == "{{{#AppGuid}}"
    assert r"Uninstall\{{#AppGuid}}_is1" in text
    assert "ComparePackedVersion(Installed, Mine) > 0" in text
    assert "NewerVersionIn(HKLM64, Found) or NewerVersionIn(HKCU, Found)" in text
    checker = (PACKAGING / "check_installers.py").read_text(encoding="utf-8")
    assert 'INNO_GUID = "{41AC819B-6DE1-4ED3-92BD-7123CD83E95C}"' in checker


# ------------------------------------------------------------ RF-5 to RF-17: the WiX package (.msi)

_WXS = "{http://wixtoolset.org/schemas/v4/wxs}"
_WXL = "{http://wixtoolset.org/schemas/v4/wxl}"


def _package():
    return ET.parse(WINDOWS / "ogr-infrablock.wxs").getroot().find(f"{_WXS}Package")


def test_rf5_rf14_msi_one_package_for_both_scopes_all_users_without_a_ui():
    package = _package()
    assert package.get("Scope") == "perUserOrMachine" and package.get("Name") == "OGR InfraBlock"
    ui = package.find("{http://wixtoolset.org/schemas/v4/wxs/ui}WixUI")
    assert ui is not None and ui.get("Id") == "WixUI_Advanced"
    properties = {p.get("Id"): p.get("Value") for p in package.findall(f"{_WXS}Property")}
    assert properties["WixAppFolder"] == "WixPerMachineFolder"
    folder = package.find(f"{_WXS}SetProperty")
    assert folder.get("Id") == "WixPerUserFolder" and folder.get("Value").startswith("[LocalAppDataFolder]Programs")
    assert 'remove_property(out, "MSIINSTALLPERUSER")' in (PACKAGING / "build.py").read_text(encoding="utf-8")


def test_rf11_rf12_msi_a_fixed_upgrade_code_a_product_code_per_version_no_downgrade():
    package = _package()
    assert package.get("UpgradeCode") == "$(var.UpgradeCode)" and package.get("ProductCode") == "$(var.ProductCode)"
    upgrade = package.find(f"{_WXS}MajorUpgrade")
    assert upgrade.get("DowngradeErrorMessage") == "!(loc.NewerInstalled)" and upgrade.get("IgnoreLanguage") == "yes"
    build = _build()
    assert build.UPGRADE_CODE == "B108D512-A920-4AB8-B6D7-E2B83B3A399F"
    assert build.product_code("0.1.0") == build.product_code("0.1.0") != build.product_code("0.1.1")
    # never the code of another program of the suite (OGR Data's), nor the Inno AppId
    assert build.UPGRADE_CODE not in ("748F8AF0-FAAE-4D4E-9B35-E2F8817169C4", "41AC819B-6DE1-4ED3-92BD-7123CD83E95C")


def test_rf5_rf8_rf13_rf17_msi_shortcuts_association_and_licence():
    package = _package()
    features = {f.get("Id"): f for f in package.findall(f"{_WXS}Feature")}
    assert features["Main"].get("Level") == "1" and features["Main"].get("AllowAbsent") == "no"
    assert int(features["DesktopShortcut"].get("Level")) > 1  # above INSTALLLEVEL: off unless chosen (RF-5)
    assert {"MainExecutable", "StartMenuShortcut"} <= {c.get("Id") for c in features["Main"].findall(
        f"{_WXS}ComponentRef")}
    exe = next(c for c in package.iter(f"{_WXS}Component") if c.get("Id") == "MainExecutable")
    assert exe.find(f"{_WXS}File").get("Source").endswith(r"\OGR InfraBlock.exe")
    progid = exe.find(f"{_WXS}ProgId")
    assert progid.get("Id") == "OGRInfraBlock.Project" and progid.get("Advertise") == "no"
    extension = progid.find(f"{_WXS}Extension")
    assert extension.get("Id") == "ogrib" and extension.find(f"{_WXS}Verb").get("Argument") == '"%1"'
    variables = {v.get("Id"): v.get("Value") for v in package.findall(f"{_WXS}WixVariable")}
    assert variables["WixUILicenseRtf"] == "$(var.LicenseRtf)"
    # the settings' key (QSettings: «OpenGeoRock Suite\OGR InfraBlock») is never an installer key path (RF-13)
    for value in package.iter(f"{_WXS}RegistryValue"):
        assert "OpenGeoRock Suite" not in value.get("Key")


def test_rf4_msi_texts_in_both_languages():
    keys = {}
    for culture in ("en-US", "es-ES"):
        root = ET.parse(WINDOWS / f"{culture}.wxl").getroot()
        assert root.get("Culture") == culture
        keys[culture] = {s.get("Id"): s.get("Value") for s in root.findall(f"{_WXL}String")}
    assert set(keys["en-US"]) == set(keys["es-ES"])
    used = set(re.findall(r"!\(loc\.(\w+)\)", (WINDOWS / "ogr-infrablock.wxs").read_text(encoding="utf-8")))
    assert used == set(keys["en-US"]), used ^ set(keys["en-US"])
    assert all(keys["en-US"][k] != keys["es-ES"][k] for k in keys["en-US"])
    assert keys["es-ES"]["ProjectFileType"] == "Proyecto de OGR InfraBlock"


def test_rf17_the_licence_page_of_the_msi():
    build = _build()
    rtf = build.license_rtf("GNU {AFFERO}\\ Sáez\nline two")
    assert rtf.startswith(r"{\rtf1") and rtf.rstrip().endswith("}")
    assert r"GNU \{AFFERO\}\\ S\u225?ez\par" in rtf and "line two" in rtf
    licence = build.license_rtf((ROOT / "LICENSE").read_text(encoding="utf-8"))
    assert "GNU AFFERO GENERAL PUBLIC LICENSE" in licence
    licence.encode("ascii")


def _msi_tools():
    if sys.platform != "win32":
        raise unittest.SkipTest("Windows Installer databases (msi.dll) exist only on Windows")
    return _module("ogr_infrablock_msi_tools", WINDOWS / "msi_tools.py")


def test_rf4_every_spanish_variant_and_nothing_else():
    lcids = _msi_tools().spanish_lcids()
    assert {1034, 3082, 2058, 11274, 22538} <= set(lcids)  # es-ES (both sorts), es-MX, es-AR, es-419
    assert all(lcid & 0x3FF == 0x0A for lcid in lcids) and len(set(lcids)) == len(lcids) == 22
    assert 1033 not in lcids


def test_rf4_the_language_transform_round_trip():
    msi = _msi_tools()
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-msi-"))
    try:
        base, spanish = folder / "en.msi", folder / "es.msi"
        msi.create_minimal(base, 1033, "Project file")
        msi.create_minimal(spanish, 3082, "Fichero de proyecto")
        msi.embed_language(base, spanish, msi.spanish_lcids())
        assert sorted(msi.storages(base)) == sorted(str(lcid) for lcid in msi.spanish_lcids())
        platform, languages = msi.template(base).split(";")
        assert platform == "x64" and languages.split(",")[0] == "1033"
        assert msi.property_value(base, "ProductName") == "Project file"  # the package itself stays English
    finally:
        shutil.rmtree(folder, ignore_errors=True)


# ------------------------------------------------------------ RF-3: the wizard images


def _branding():
    return _module("ogr_infrablock_branding", WINDOWS / "branding.py")


def test_rf3_the_wizard_images_come_from_the_icon_at_their_sizes():
    qapp()
    branding = _branding()
    assert branding.ICON == ROOT / "ogr_infrablock" / "gui" / "icons" / "app" / "ogr-infrablock-256.png"
    folder = Path(tempfile.mkdtemp(prefix="ogr-infrablock-branding-"))
    try:
        images = branding.make_images(folder)
        from PySide6.QtGui import QColor, QImage

        banner, dialog = QImage(str(images["msi_banner"])), QImage(str(images["msi_dialog"]))
        assert (banner.width(), banner.height()) == (493, 58) and (dialog.width(), dialog.height()) == (493, 312)
        sizes = [(QImage(str(p)).width(), QImage(str(p)).height()) for p in images["inno_side"]]
        assert sizes == [(164, 314), (205, 393), (246, 471), (328, 628), (410, 785)]
        assert [QImage(str(p)).width() for p in images["inno_small"]] == [55, 69, 83, 110, 138]
        # the icon's green is in the banner (its wedge), not WiX's default picture
        green = QColor(branding.GREEN)
        found = {banner.pixelColor(x, y).name() for x in range(430, 493) for y in range(58)}
        assert any(abs(QColor(c).green() - green.green()) < 40 and QColor(c).green() > QColor(c).red() + 30
                   for c in found)
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def test_rf3_both_installers_use_the_images():
    iss = _setup()
    assert iss["DisableWelcomePage"] == "no"  # the first page shows the large image
    assert iss["WizardImageFile"] == "{#WizardImages}" and iss["WizardSmallImageFile"] == "{#WizardSmallImages}"
    assert iss["SetupIconFile"] == "{#IconFile}"
    variables = {v.get("Id"): v.get("Value") for v in _package().findall(f"{_WXS}WixVariable")}
    assert variables["WixUIBannerBmp"] == "$(var.BannerBmp)" and variables["WixUIDialogBmp"] == "$(var.DialogBmp)"


# ------------------------------------------------------------ RF-18: OpenGL asked to a child in a frozen program

_NO_GL = "import sys; open(sys.argv[1], 'w').write('VTK has no OpenGL 3.2 off screen here\\n'); sys.exit(1)"


def _asked(command):
    """What OGR-CoreBlock's test of OpenGL (its spec 015, RF-14, since v0.1.21) says as a frozen program with
    ``command`` as its child: (VTK paints, why not); its answer forgotten after (rule 5)."""

    from ogr_coreblock.ui.view3d import scene

    kept = (scene._AVAILABLE, scene._REASON, scene._RENDERER, scene._OIT)
    try:
        scene._probe(frozen=True, command=command)
        return bool(scene._AVAILABLE), scene._REASON
    finally:
        scene._AVAILABLE, scene._REASON, scene._RENDERER, scene._OIT = kept


def test_rf18_a_child_that_cannot_paint_is_said_with_its_reason():
    """The core reads the child's report: what it wrote, or its code when it ends without a word."""

    assert _asked([sys.executable, "-c", _NO_GL]) == (False, "VTK has no OpenGL 3.2 off screen here")
    answer = _asked([sys.executable, "-c", "import os; os._exit(5)"])
    assert answer[0] is False and "5" in answer[1]


def test_rf18_the_child_of_the_program_says_what_the_core_says_here():
    """The program's own child (``--opengl-probe REPORT``, the option the core runs a frozen program with) runs the
    core's test: on this computer it answers as the core's child does. It is handled before the single instance."""

    from ogr_coreblock.ui.view3d import PROBE_OPTION
    from ogr_coreblock.ui.view3d.scene import rendering_available, rendering_reason

    assert PROBE_OPTION == "--opengl-probe"
    answer = _asked([sys.executable, "-m", "ogr_infrablock", PROBE_OPTION])
    assert answer[0] == rendering_available(), (answer, rendering_reason())
    main = (ROOT / "ogr_infrablock" / "__main__.py").read_text(encoding="utf-8")
    assert main.index('"--opengl-probe"') < main.index("single_instance.forward")


# ------------------------------------------------------------ RF-10: the downloads in the READMEs


def test_rf10_both_readmes_say_what_to_download():
    for name in ("README.md", "README.es.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        for file in ("-windows-x64-setup.exe", "-windows-x64.msi", "-macos-arm64.pkg", "_amd64.deb", ".x86_64.rpm"):
            assert file in text, (name, file)
        assert "SmartScreen" in text, name
        assert "https://github.com/samuelsl27/OGR-InfraBlock/releases" in text, name


def test_the_publisher_is_the_author_and_no_institution_is_named():
    """Spec 001, decision 76: nothing the user reads in an installer names the university."""

    build = _build()
    assert build.PUBLISHER == "Samuel Sáez López" == _setup()["AppPublisher"] == _package().get("Manufacturer")
    for path in (PACKAGING / "macos" / "welcome.html", PACKAGING / "README.txt"):
        text = path.read_text(encoding="utf-8")
        assert "Cartagena" not in text and "UPCT" not in text, path.name


def test_rf6_rf10_the_readmes_offer_this_version_and_the_least_macos_of_the_package():
    import ogr_infrablock

    build, version = _build(), ogr_infrablock.__version__
    for name in ("README.md", "README.es.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        for system in ("win32", "darwin", "linux"):
            for file in build.installer_names(version, system):
                assert f"`{file}`" in text, (name, file)
        assert f"macOS {build.MACOS_MINIMUM}+" in text, name
    assert (PACKAGING / "README.txt").read_text(encoding="utf-8").count(f"macOS {build.MACOS_MINIMUM} ") == 2
    assert float(build.MACOS_MINIMUM) >= 14.4  # what Qt 6.12 supports (its documentation, «Qt for macOS»)


# ------------------------------------------------------------ RF-6 to RF-8: macOS and Linux


def test_rf6_rf13_the_macos_installer_shows_the_icon_the_licence_and_what_it_installs():
    macos = PACKAGING / "macos"
    root = ET.parse(macos / "distribution.xml").getroot()
    assert root.find("background").get("file") == "background.png" and root.find("license").get("file") == "LICENSE.txt"
    assert root.find("welcome").get("file") == "welcome.html"
    assert root.find("volume-check/allowed-os-versions/os-version").get("min") == "{minimum}"
    build = _build()
    assert {p.get("id") for p in root.iter("pkg-ref")} == {build.BUNDLE_ID} == {"org.opengeorock.infrablock"}
    assert (macos / "ogr-infrablock.icns").read_bytes()[:4] == b"icns"
    uninstall = (macos / "uninstall.sh").read_text(encoding="utf-8")
    assert build.BUNDLE_ID in uninstall and 'rm -rf "$APP"' in uninstall
    assert 'APP="/Applications/OGR InfraBlock.app"' in uninstall


def test_rf7_rf8_the_linux_packages_have_the_menu_entry_the_icons_and_the_type():
    build, linux = _build(), PACKAGING / "linux"
    desktop = (linux / f"{build.BUNDLE_ID}.desktop").read_text(encoding="utf-8")
    for line in ("Name=OGR InfraBlock", "Exec=ogr-infrablock %f", "Icon=ogr-infrablock",
                 f"MimeType={build.MIME_TYPE};"):
        assert line in desktop.splitlines(), line
    assert all(f"{key}[es]=" in desktop for key in ("GenericName", "Comment"))
    mime = ET.parse(linux / "ogr-infrablock.xml").getroot()
    space = "{http://www.freedesktop.org/standards/shared-mime-info}"
    kind = mime.find(f"{space}mime-type")
    assert kind.get("type") == build.MIME_TYPE and kind.find(f"{space}glob").get("pattern") == "*.ogrib"
    for size in build.HICOLOR_SIZES:
        assert (build.ICON_DIR / f"ogr-infrablock-{size}.png").is_file(), size


def test_rf8_a_file_from_the_finder_opens_and_the_untouched_start_window_closes():
    """macOS hands the file over with a ``QFileOpenEvent``: it opens in its window, and the empty project the program
    started with goes away only if nobody has touched it."""

    from PySide6.QtCore import QEvent

    from _gui import folder, program
    from ogr_infrablock.gui.file_open import FileOpenFilter
    from ogr_infrablock.gui.selftest import save_project

    class Event:
        def __init__(self, path):
            self.path = path

        def type(self):
            return QEvent.Type.FileOpen

        def file(self):
            return str(self.path)

    with folder() as where:
        path = save_project(where / "Túnel ñ.ogrib")
        for touched in (False, True):
            with program() as app:
                start = app.new_project()
                opener = FileOpenFilter(app, start)
                try:
                    if touched:
                        start.run("excavation_set", trend=30.0)
                        assert start.document.modified
                    assert opener.eventFilter(app.qapp, Event(path)) is True
                    names = [w.project_name() for w in app.windows()]
                    assert path.name in names and (start in app.windows()) is touched, (touched, names)
                    assert opener.eventFilter(app.qapp, QEvent(QEvent.Type.User)) is False
                finally:
                    app.qapp.removeEventFilter(opener)
                    opener.deleteLater()
