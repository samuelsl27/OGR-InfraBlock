# SPDX-License-Identifier: AGPL-3.0-or-later
# Copyright (C) 2026 Samuel Sáez López — Universidad Politécnica de Cartagena
"""Spec 004, RF-27: importing joints with OGR-CoreBlock 011, on synthetic files the tests write.

- The mean of a set whose poles are symmetric about a plane is that plane (vector mean, Fisher 1953).
- Weighted, the mean of two poles on a line of survey is their sum with the weights of Terzaghi (1965),
  1/|n·l| (n the pole, l the line), to 1e-9°.
- Sets, single planes and user planes; repeated planes in or out; replace or append; the first property;
  what was not read said with its line and reason."""

from __future__ import annotations

import math

import numpy as np
from _joint_files import archive, around, data_text, folder, normal, plane, pole, results, views_text, write

from ogr_infrablock.core.joints.importing import imported_joints, planes_of, read, report
from ogr_infrablock.core.joints.model import JOINTS, Joint, Joints, default_property
from ogr_infrablock.core.messages import ProjectError

TOL = 1e-9


def _close(found, expected) -> bool:
    (dip, direction), (dip_e, direction_e) = found, expected
    turn = (direction - direction_e + 180.0) % 360.0 - 180.0
    return abs(dip - dip_e) < TOL and abs(turn) < TOL


def _set_rows():
    """Set 1: two planes symmetric about 50/100; set 2: two planes on the line of survey L1 (trend 0,
    plunge 0); a pole without set; set 3 with no pole of its own in the views (only named)."""

    rows = [[repr(d), repr(a), "1", ""] for d, a in around(50.0, 100.0, 12.0)]
    rows += [["40.0", "0.0", "2", "L1"], ["60.0", "30.0", "2", "L1"], ["70.0", "200.0", "", ""]]
    return rows


TRAVERSES = ({"ID": "L1", "Type": "0", "Orientation": "0", "Coord1": "0", "Coord2": "0"},)
COLUMNS = ("Dip", "Dip Direction", "Set", "Traverse")


def _archive(where):
    return write(where, "survey.zzz", archive([
        ("a", data_text(_set_rows(), columns=COLUMNS, traverses=TRAVERSES)),
        ("b", views_text(sets=((1, "Bedding"), (2, "Joint set B"), (3, "Empty")),
                         user_planes=((1, "pit slope", 315, 45),)))]))


def test_the_mean_of_a_symmetric_set_is_its_plane_and_weighted_is_the_sum_by_terzaghi():
    with folder() as where:
        imported = read(_archive(where))
    plain = planes_of(imported, ("sets",), weighted=False, duplicates=True)
    assert len(plain.planes) == 2, "the empty set has no mean"
    assert _close(plain.planes[0], (50.0, 100.0))
    n1, n2 = normal(40.0, 0.0), normal(60.0, 30.0)
    line = np.array([0.0, 1.0, 0.0])
    assert _close(plain.planes[1], plane(n1 + n2))
    weighted = planes_of(imported, ("sets",), weighted=True, duplicates=True)
    w1, w2 = 1.0 / abs(n1 @ line), 1.0 / abs(n2 @ line)
    assert _close(weighted.planes[1], plane(w1 * n1 + w2 * n2))
    assert not _close(weighted.planes[1], plain.planes[1]), "the weights move the mean (rule 7)"
    # the set without poles is said, with its name
    assert [s.code for s in plain.notes] == ["import.set_without_mean"] and plain.notes[0].fields["name"] == "Empty"


def test_single_planes_and_user_planes_and_the_repeated_ones():
    rows = [["40", "250", "", ""], ["40", "250", "", ""], ["41", "251", "", ""]]
    with folder() as where:
        path = write(where, "x.zzz", archive([("a", data_text(rows, columns=COLUMNS)),
                                              ("b", views_text(user_planes=((1, "pit slope", 315, 45),)))]))
        imported = read(path)
    def rounded(found):
        return tuple((round(d, 9), round(a, 9)) for d, a in found.planes)

    every = planes_of(imported, ("planes",), weighted=False, duplicates=True)
    assert rounded(every) == ((40.0, 250.0), (40.0, 250.0), (41.0, 251.0))
    single = planes_of(imported, ("planes",), weighted=False, duplicates=False)
    assert rounded(single) == ((40.0, 250.0), (41.0, 251.0)) and single.left_out == 1
    users = planes_of(imported, ("user_planes",), weighted=False, duplicates=True).planes
    assert len(users) == 1 and _close(users[0], (45.0, 135.0))
    both = planes_of(imported, ("planes", "user_planes"), weighted=False, duplicates=False)
    assert len(both.planes) == 3


def test_a_csv_table_is_read_when_the_file_is_not_of_the_stereonet_program():
    with folder() as where:
        path = write(where, "joints.txt", "Dip;Dip Direction;Set\n45;120;A\n47;124;A\n80;10;B\nx;10;B\n")
        imported = read(path)
    found = planes_of(imported, ("sets",), weighted=False, duplicates=True)
    assert len(found.planes) == 2 and _close(found.planes[1], (80.0, 10.0))
    told = report(imported)
    assert [s.english for s in told.skipped] == ["Line 5: the orientation is not a number"]


def test_a_file_that_is_not_of_joints_is_refused_with_its_reason():
    cases = {
        "picture.png": (b"\x89PNG\r\n\x1a\n\x00\x00", "import.unknown"),
        "old.txt": (data_text([["40", "250"]], version="6.004"), "import.version_unknown"),
        "table.csv": ("Name;Value\nA;1\n", "import.csv_columns_unknown"),
    }
    with folder() as where:
        for name, (content, code) in cases.items():
            try:
                read(write(where, name, content))
            except ProjectError as error:
                assert error.said.code == code, (name, error.said.code)
            else:
                raise AssertionError(f"{name} was read")
        try:
            read(where / "missing.csv")
        except ProjectError as error:
            assert error.said.code == "file.cannot_read"
        else:
            raise AssertionError("a missing file was read")


def test_what_the_file_brings_and_is_not_imported_is_said():
    with folder() as where:
        imported = read(_archive(where))
    told = report(imported)
    assert [s.name for s in imported.sets] == ["Bedding", "Joint set B", "Empty"]
    assert told.not_imported, "the archive brings views that are not imported"
    assert all(s.code.startswith("import.not.") for s in told.not_imported)


# ------------------------------------------------------------ versions 7 and 9 (decision 17)


def _refusal(name: str, content) -> ProjectError:
    with folder() as where:
        try:
            read(write(where, name, content))
        except ProjectError as error:
            return error
    raise AssertionError(f"{name} was read")


def test_decision17_a_project_of_version_7_is_read_as_one_of_version_8():
    found = []
    for version in ("7.004", "8.027"):
        with folder() as where:
            imported = read(write(where, "x.txt", data_text(_set_rows(), columns=COLUMNS, traverses=TRAVERSES,
                                                            version=version)))
        found.append(planes_of(imported, ("sets", "planes"), weighted=True, duplicates=True))
    assert found[0] == found[1] and len(found[0].planes) == 7


def test_decision17_a_results_file_gives_its_sets_with_its_own_weights():
    """The weighted mean is the sum of the normals with the weights of the file (Terzaghi 1965; Fisher 1953)."""

    poles = [pole(d, a, "Bedding") for d, a in around(50.0, 100.0, 12.0)]
    poles += [pole(40.0, 0.0, "B", weight=1.0), pole(60.0, 30.0, "B", weight=3.0)]
    with folder() as where:
        imported = read(write(where, "r.zzz", results(poles, sets=("Bedding", "B"))))
    plain = planes_of(imported, ("sets",), weighted=False, duplicates=True)
    weighted = planes_of(imported, ("sets",), weighted=True, duplicates=True)
    assert _close(plain.planes[0], (50.0, 100.0)) and _close(weighted.planes[0], (50.0, 100.0))
    assert _close(weighted.planes[1], plane(normal(40.0, 0.0) + 3.0 * normal(60.0, 30.0)))
    assert _close(plain.planes[1], plane(normal(40.0, 0.0) + normal(60.0, 30.0)))


def test_decision17_a_version_that_is_not_read_or_not_said_and_a_damaged_file_have_their_reason():
    sample = results([pole(40.0, 250.0)])
    said = _refusal("r.zzz", results([pole(40.0, 250.0)], version=(10, 2))).said
    assert said.code == "import.version_unknown" and "version 10.2 of" in said.english
    assert "versions 7 and 8" in said.english and "version 9" in said.english
    for name, content in (("r.zzz", results([pole(40.0, 250.0)], version=None)),
                          ("p.txt", data_text([["40", "250"]], version=""))):
        assert _refusal(name, content).said.code == "import.version_missing", name
    whole = archive([("a", data_text([["40", "250"]] * 50))])
    for name, content in (("cut.zzz", sample[:700]), ("project.zzz", whole[:len(whole) // 2])):
        said = _refusal(name, content).said
        assert said.code == "import.archive_damaged" and "«»" not in said.english, (name, said.english)


def test_decision17_the_notices_of_a_results_file_say_the_pole_and_their_own_reason():
    poles = [pole(40.0, 250.0, "A"), pole(41.0, 250.0, "Twice"), pole(42.0, 250.0, "A", weight=0.0),
             pole(43.0, 250.0, 7), pole(math.nan, 250.0, "A")]
    with folder() as where:
        imported = read(write(where, "r.zzz", results(
            poles, sets=("A", "Twice", "Twice"), UserPlanes=[1], Traverses=[1], SpacingStatistics=[1],
            PersistenceStatistics=[1], Unheard=[1])))
        text = read(write(where, "d.txt", data_text([["40", "250", "x"]], columns=("Dip", "Dip Direction", "Set"))))
    told = report(imported)
    assert [s.english for s in told.skipped] == ["Pole 5: the orientation is not a number"]
    assert [s.english for s in told.notices] == [
        "Pole 2: several sets have the name of its set: the plane has no set",
        "Pole 3: the weight of Terzaghi is not a number greater than 0: weighted, its set has no mean plane",
        "Pole 4: the set is not given by a name: the plane has no set"]
    assert {s.code for s in told.not_imported} == {"import.not." + key for key in (
        "user_planes", "traverses", "spacing_statistics", "persistence_statistics", "other_data")}
    # in a text the line is a line, and the set a number
    (notice,) = report(text).notices
    assert notice.code == "import.row" and notice.fields["reason"].code == "import.code.set_id_invalid"


def test_decision18_a_set_without_a_mean_says_why():
    """No poles, a weight of Terzaghi that is not valid (only when weighted) or every quantity 0."""

    poles = [pole(40.0, 250.0, "Weight"), pole(42.0, 252.0, "Weight", weight=0.0),
             {**pole(70.0, 10.0, "Zero"), "Quantity": 0.0}, pole(20.0, 100.0, "Good")]
    with folder() as where:
        imported = read(write(where, "r.zzz", results(poles, sets=("Weight", "Zero", "Empty", "Good"))))
    zero_and_empty = ["The set «Zero» has no mean plane: the quantity of its poles is 0",
                      "The set «Empty» has no poles: it has no mean plane"]
    plain = planes_of(imported, ("sets",), weighted=False, duplicates=True)
    assert [n.english for n in plain.notes] == zero_and_empty and len(plain.planes) == 2
    weighted = planes_of(imported, ("sets",), weighted=True, duplicates=True)
    assert [n.english for n in weighted.notes] == [
        "The set «Weight» has no weighted mean plane: some of its poles have no valid weight of Terzaghi",
        *zero_and_empty] and len(weighted.planes) == 1


def test_decision17_everything_the_core_can_say_of_a_file_has_its_message():
    """What OGR-CoreBlock may answer, read in its code, has a message of its own here and never the general one."""

    import re
    from pathlib import Path

    import ogr_coreblock.io as core

    from ogr_infrablock.core.joints import importing

    code = "".join(p.read_text(encoding="utf-8") for p in Path(core.__file__).parent.glob("*.py"))
    reasons = set(re.findall(r'JointImportError\(\s*"(\w+)"', code))
    assert "archive_damaged" in reasons
    # the first is tried as a CSV table; the second needs an argument this program does not give
    assert reasons - {"not_a_joint_file", "option_not_applicable"} <= set(importing.ERRORS)
    codes = set(re.findall(r"RowIssue\([^\n]*?Code\.(\w+)", code))
    assert "SET_NAME_AMBIGUOUS" in codes
    assert codes <= {c.name for c in importing.ROW_MESSAGES}, codes - {c.name for c in importing.ROW_MESSAGES}
    keys = set(re.findall(r'not_imported(?:\.add\(| = \{| \|= \{)"(\w+)"', code))
    keys |= {"user_planes", "traverses", "spacing_statistics", "persistence_statistics", "other_data"}
    assert "set_statistics" in keys and keys <= set(importing.NOT_IMPORTED), keys - set(importing.NOT_IMPORTED)


def _joints(*orientations, combination=(1, 2, 3)) -> Joints:
    second = default_property().__class__("p2", "Smooth")
    return Joints(tuple(Joint(d, a, "p2") for d, a in orientations), combination, (default_property(), second))


def test_replacing_puts_the_combination_back_to_1_2_3_and_appending_keeps_it():
    joints = _joints((45.0, 180.0), (45.0, 60.0), (45.0, 300.0), (70.0, 10.0), combination=(4, 2, 1))
    planes = ((30.0, 10.0), (35.0, 100.0), (40.0, 200.0))
    replaced, added, left = imported_joints(joints, planes, replace=True, duplicates=True)
    assert [(j.dip, j.dip_direction, j.property) for j in replaced.joints] == \
        [(30.0, 10.0, "p1"), (35.0, 100.0, "p1"), (40.0, 200.0, "p1")]
    assert replaced.combination == (1, 2, 3) and replaced.properties == joints.properties
    assert (added, left) == (3, 0)
    appended, added, _ = imported_joints(joints, planes, replace=False, duplicates=True)
    assert appended.count == 7 and appended.combination == (4, 2, 1) and added == 3
    assert appended.joints[4].property == "p1"


def test_appending_leaves_out_the_planes_that_are_already_joints_unless_asked():
    joints = _joints((45.0, 180.0), (45.0, 60.0), (45.0, 300.0))
    planes = ((45.0, 60.0), (20.0, 20.0), (20.0, 20.0))
    fewer, added, left = imported_joints(joints, planes, replace=False, duplicates=False)
    assert fewer.count == 4 and (added, left) == (1, 2)
    every, added, left = imported_joints(joints, planes, replace=False, duplicates=True)
    assert every.count == 6 and (added, left) == (3, 0)


def test_fewer_than_three_joints_or_nothing_to_import_is_refused():
    joints = JOINTS.default()
    for planes, code in ((((30.0, 10.0), (35.0, 100.0)), "import.too_few"), ((), "import.nothing")):
        try:
            imported_joints(joints, planes, replace=True, duplicates=True)
        except ProjectError as error:
            assert error.said.code == code
        else:
            raise AssertionError(f"{planes} was imported")
    # appending one or two is fine: there are three already
    assert imported_joints(joints, ((30.0, 10.0),), replace=False, duplicates=True)[0].count == 4


def test_the_dip_direction_of_an_imported_plane_is_normalised():
    joints, _, _ = imported_joints(JOINTS.default(), ((30.0, 360.0), (20.0, -10.0), (10.0, 5.0)), replace=True,
                                   duplicates=True)
    assert [j.dip_direction for j in joints.joints] == [0.0, 350.0, 5.0]
    assert math.isfinite(joints.joints[0].dip)


# ------------------------------------------------------------ the K of Fisher (spec 012, decision 47; R01-33)


def test_decision47_the_table_goes_to_fisher_only_when_a_joint_imported_brings_its_k():
    """Spec 012, decision 47 (2): with ``fisher`` and no K in what is imported (planes, sets of one pole), the
    statistics of the table stay as they were and the deviations are not turned into K."""

    from dataclasses import replace

    before = replace(JOINTS.default(), statistics="none", fisher_option="std")
    before = replace(before, joints=(replace(before.joints[0], dispersion=7.0),) + before.joints[1:])
    planes = ((30.0, 10.0), (35.0, 100.0))
    kept, _, _ = imported_joints(before, planes, replace=False, duplicates=True, fisher=(None, None))
    assert (kept.statistics, kept.fisher_option) == ("none", "std") and kept.joints[0].dispersion == 7.0
    assert all(j.dispersion is None for j in kept.joints[3:])
    turned, _, _ = imported_joints(before, planes, replace=False, duplicates=True, fisher=(None, 40.0))
    assert (turned.statistics, turned.fisher_option) == ("fisher", "k")
    assert math.isclose(turned.joints[0].dispersion, (81.0 / 7.0) ** 2) and turned.joints[4].dispersion == 40.0


def test_decision47_a_set_of_one_pole_or_of_equal_poles_has_no_k_and_its_joint_is_fixed():
    """Spec 012, decision 47 (5): K = (N − 1)/(N − R) (Fisher 1953) is not defined with one pole and is infinite with
    poles all equal: the joint of the set has no dispersion."""

    rows = [["40.0", "250.0", "1"], ["20.0", "100.0", "2"], ["20.0", "100.0", "2"], ["70.0", "10.0", "3"],
            ["72.0", "14.0", "3"]]
    with folder() as where:
        imported = read(write(where, "sets.zzz", archive([
            ("a", data_text(rows, columns=("Dip", "Dip Direction", "Set"))),
            ("b", views_text(sets=((1, "One"), (2, "Equal"), (3, "Two"))))])))
    found = planes_of(imported, ("sets",), weighted=False, duplicates=True)
    assert found.fisher[:2] == (None, None) and found.fisher[2] > 0.0


def test_decision47_the_note_of_what_changes_in_the_joints_there_are_when_appending_with_k():
    """Spec 012, decision 47 (4): the table goes to Fisher with K; appending, the distributions of dip and dip
    direction of the joints already there stop acting, or their dispersions start acting, and that is said. Replacing,
    with deviations (the same distribution as K) or already with Fisher, nothing is said."""

    from dataclasses import replace

    from ogr_infrablock.core.joints.importing import fisher_note
    from ogr_infrablock.core.probabilistic.model import Dist

    base = JOINTS.default()
    normal_dist = Dist("normal", 2.0, 5.0, 5.0)
    by_dip = replace(base, statistics="dip_dip_direction",
                     joints=(replace(base.joints[0], dip_stats=normal_dist),) + base.joints[1:])
    assert fisher_note(by_dip, replace=False).code == "import.fisher_stops"
    assert fisher_note(by_dip, replace=True) is None
    assert fisher_note(replace(by_dip, joints=base.joints), replace=False) is None, "no distribution to stop"
    with_deviation = replace(base, joints=(replace(base.joints[0], dispersion=7.0),) + base.joints[1:])
    assert fisher_note(replace(with_deviation, statistics="none"), replace=False).code == "import.fisher_starts"
    assert fisher_note(replace(with_deviation, statistics="fisher"), replace=False) is None
    assert fisher_note(replace(base, statistics="none"), replace=False) is None, "no dispersion to start"
