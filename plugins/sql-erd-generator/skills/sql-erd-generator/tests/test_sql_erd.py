"""Run: python3 tests/test_sql_erd.py"""
import contextlib
import io
import json
import os
import pathlib
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import erd_files          # noqa: E402
import sql_erd            # noqa: E402
from erd_sql import scan_uses  # noqa: E402


def read(*path):
    return pathlib.Path(*path).read_text(encoding="utf-8")


def build(files, *options):
    """files: {name: sql}. Returns schema.json as a dict, tables keyed by id, and the folder's text files."""
    with tempfile.TemporaryDirectory() as tmp:
        for name, sql in files.items():
            path = os.path.join(tmp, "in", name)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(sql)
        with contextlib.redirect_stdout(io.StringIO()):
            code = sql_erd.main([os.path.join(tmp, "in"), "--out", os.path.join(tmp, "out"), "--formats", "html,md,svg", *options])
        assert code == 0
        data = json.loads(read(tmp, "out", "schema.json"))
        data["t"] = {t["id"]: t for t in data["tables"]}
        for f in ("erd.md", "erd.svg", "erd.html"):
            data[f] = read(tmp, "out", f)
        return data


def column(data, table, name):
    return next(c for c in data["t"][table]["columns"] if c["name"] == name)


def names(data, table):
    return [c["name"] for c in data["t"][table]["columns"]]


def order_of(*paths):
    scripts = [erd_files.Script(p, "") for p in paths]
    erd_files.classify(scripts)
    for s in scripts:
        scan_uses(s)
    return erd_files.order(scripts)


class Names(unittest.TestCase):
    def read(self, *paths):
        scripts = [erd_files.Script(p, "") for p in paths]
        erd_files.classify(scripts)
        return [(s.module, s.kind, s.seq) for s in scripts]

    def test_common_styles(self):
        got = self.read("leave_feature.sql", "leave_service_02_half_day.sql", "LeaveService3.sql", "V1.4__leave_service.sql",
                        "service-leave-05.sql", "leave_carry_forward_service_6.sql", "HRMS-912_leave_service_v7.sql")
        self.assertEqual([g[0] for g in got], ["leave"] * 7)
        self.assertEqual([g[1] for g in got], ["feature"] + ["service"] * 6)
        self.assertEqual([g[2] for g in got], [(), (2,), (3,), (1, 4), (5,), (6,), (7,)])

    def test_folder_names_help(self):
        self.assertEqual(self.read("leave/feature/001.sql", "leave/service/002.sql"), [("leave", "feature", (1,)), ("leave", "service", (2,))])

    def test_ten_runs_after_two_and_dates_sort(self):
        self.assertEqual([s.name for s in order_of("a_service_10.sql", "a_service_2.sql", "a_feature.sql")],
                         ["a_feature.sql", "a_service_2.sql", "a_service_10.sql"])
        self.assertEqual([s.name for s in order_of("a_service_05012026.sql", "a_service_20122025.sql")],
                         ["a_service_20122025.sql", "a_service_05012026.sql"])

    def test_ticket_and_version_disagree(self):
        scripts = order_of("AB-20_x_service_v1.10.sql", "AB-30_x_service_v1.9.sql")
        self.assertEqual([s.ticket for s in scripts], [30, 20])
        self.assertIn("ticket is older", scripts[1].doubts[0])

    def test_rollback_left_out(self):
        d = build({"a_feature.sql": "create table a(id int primary key);", "a_service_1_rollback.sql": "drop table a;"})
        self.assertIn("a", d["t"])
        self.assertEqual(len(d["leftOut"]), 1)

    def test_pattern(self):
        d = build({"x.leave.F.sql": "create table a(id int);", "x.leave.S.3.sql": "alter table a add b int;"},
                  "--pattern", r"x\.(?P<module>\w+)\.(?P<kind>[FS])(\.(?P<seq>\d+))?")
        self.assertEqual([(s["module"], s["kind"]) for s in d["scripts"]], [("leave", "feature"), ("leave", "service")])
        self.assertEqual(names(d, "a"), ["id", "b"])


class Replay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = os.path.join(HERE, "files")
        cls.d = build({f: read(folder, f) for f in os.listdir(folder)})

    def test_hard_statements(self):
        d = self.d
        self.assertEqual(set(d["t"]), {"account", "bill", "audit_log", "party", "person", "line", "uses_old", "setting", "hr.badge"})
        self.assertEqual(names(d, "account"), ["id", "display_name", "order", "tags", "meta", "amount", "ratio", "note"])
        self.assertEqual(names(d, "bill"), ["id", "account_id", "number", "issued", "due", "currency"])
        self.assertEqual(column(d, "bill", "issued")["type"], "timestamptz")
        self.assertEqual(names(d, "person"), ["id", "kind", "birth", "bill_id"])
        self.assertEqual(names(d, "audit_log")[-1], "changed_at")

    def test_links_follow_renames_and_drops(self):
        line = self.d["t"]["line"]["links"]
        self.assertEqual([(x["columns"], x["to"], x["onDelete"]) for x in line if x["declared"]], [(["invoice_id"], "bill", "cascade")])
        self.assertEqual(self.d["t"]["uses_old"]["links"], [])

    def test_if_not_exists_does_nothing(self):
        self.assertTrue(any("surprise would not be added" in c for c in self.d["checks"]))


class Links(unittest.TestCase):
    def test_two_candidates_are_asked_not_drawn(self):
        d = build({"a_feature.sql": "create table a_type(id int primary key);", "b_feature.sql": "create table b_type(id int primary key);",
                   "c_feature.sql": "create table c(id int primary key, x_type_id int, a_type_id int);"})
        self.assertEqual([x["to"] for x in d["t"]["c"]["links"]], ["a_type"])

    def test_type_must_fit(self):
        d = build({"a_feature.sql": "create table emp(id uuid primary key); create table b(id int primary key, emp_id int);"})
        self.assertEqual(d["t"]["b"]["links"], [])
        self.assertTrue(any("does not fit" in c for c in d["checks"]))

    def test_guessed_link_is_not_called_fk(self):
        d = build({"a_feature.sql": "create table emp(id int primary key); create table b(id int primary key, emp_id int, created_by int);"})
        self.assertEqual(column(d, "b", "emp_id")["keys"], ["ref"])
        self.assertNotIn("emp_id FK", d["erd.md"])
        self.assertTrue(any("b.created_by" in c for c in d["checks"]))

    def test_link_and_unlink(self):
        sql = {"a_feature.sql": "create table emp(id int primary key); create table b(id int primary key, emp_id int, boss int);"}
        d = build(sql, "--link", "b.boss=emp.id", "--unlink", "b.emp_id")
        self.assertEqual([x["columns"] for x in d["t"]["b"]["links"]], [["boss"]])

    def test_partial_set(self):
        d = build({"a_service_1.sql": "alter table core_user add column a_id int; create table a(id int primary key, r int references region(id));"})
        self.assertTrue(d["t"]["core_user"]["missing"] and d["t"]["region"]["missing"])


EVALS = os.path.join(HERE, "..", "evals")


@unittest.skipUnless(os.path.isdir(EVALS), "the packaged skill has no evals")
class EvalCases(unittest.TestCase):
    """The facts that the evals check in an agent's answer, checked here on the generator alone."""

    def case(self, name):
        folder = os.path.join(EVALS, name, "files")
        return build({f: read(folder, f) for f in os.listdir(folder)})

    def test_hr_suite(self):
        d = self.case("hr-suite-full-erd")
        self.assertEqual(set(d["t"]), set("""tenant department employee employee_document shift attendance_log
            attendance_regularization leave_type leave_policy leave_balance leave_request leave_approval leave_comp_off
            salary_structure salary_component salary_structure_line payroll_run payslip payroll_audit""".split()))
        self.assertEqual((d["counts"]["declared"], d["counts"]["guessed"]), (13, 16))
        self.assertIn("mobile_number", names(d, "employee"))
        self.assertNotIn("phone", names(d, "employee"))
        self.assertEqual(names(d, "attendance_regularization")[-2:], ["reason_code", "employee_remarks"])
        self.assertNotIn("legacy_ref", names(d, "payroll_run"))
        self.assertIn("max_consecutive_days", names(d, "leave_policy"))
        self.assertIn("color_hex", names(d, "leave_type"))

    def test_leave_partial_set(self):
        d = self.case("leave-partial-set")
        self.assertEqual([s["sequence"] for s in d["scripts"]], [[1], [1, 2], [1, 9], [1, 10]])
        self.assertEqual(names(d, "leave_request"), ["leave_request_id", "emp_id", "leave_type_id", "approver_emp_id", "reason_id"])
        self.assertEqual(names(d, "leave_type"), ["leave_type_id", "name"])
        self.assertTrue(any("max_days would not be added" in c for c in d["checks"]))
        self.assertTrue(d["t"]["employee_master"]["missing"] and d["t"]["notification_template"]["missing"])


class Safe(unittest.TestCase):
    def test_text_from_sql_is_escaped(self):
        d = build({"a_feature.sql": "create table \"<img src=x>\"(id int primary key); comment on table \"<img src=x>\" is '</script><script>alert(1)</script>';"})
        self.assertNotIn("<img src=x>", d["erd.html"])
        self.assertNotIn("<script>alert", d["erd.html"])
        self.assertNotIn("<img src=x>", d["erd.svg"])


if __name__ == "__main__":
    unittest.main()
