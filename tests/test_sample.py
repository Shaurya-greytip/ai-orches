"""The planted mistakes, end to end, with a real Gradle build. Slow: make test-sample"""
import json
import os

import plant
import pytest
from conftest import py, run

pytestmark = pytest.mark.skipif(os.environ.get("DEVFLOW_GRADLE") != "1", reason="set DEVFLOW_GRADLE=1")
P = "src/main/java/com/acme/shop/order/DiscountPolicy.java"


def test_every_planted_mistake_is_found(tmp_path):
    shop = tmp_path / "shop"
    plant.plant(str(shop), True)
    svc = shop / "order-service"
    code, out = run(["../gradlew", "-q", "test", "jacocoTestReport", "checkstyleMain", "checkstyleTest", "pmdMain", "spotbugsMain"], cwd=svc)
    assert code == 0, out[-1500:]
    q = json.loads(py("prove/scripts/quality_check.py", svc, "--base", "main", "--json")[1])
    assert {x["rule"] for x in q["new"]} == {"UnusedPrivateField", "EmptyCatchBlock", "UUF_UNUSED_FIELD"}
    assert all("DiscountPolicy" in x["file"] for x in q["new"]) and q["old_problems"] == 3
    assert sorted(x["why"] for x in q["flags"]) == ["hides the line from Sonar", "test does not run"]
    c = json.loads(py("prove/scripts/coverage_check.py", svc, "--base", "main", "--story", "docs/stories/SHOP-7", "--json")[1])
    assert c["missing"] == ["C3: skipped", "C4: no test"]
    b = tmp_path / "b.json"
    b.write_text(json.dumps([{"rule": "R1", "file": P, "old": "movePointLeft(1)", "new": "movePointLeft(2)"}, {"rule": "R1", "file": P, "old": ">= 0", "new": "> 0"}]))
    out = py("prove/scripts/break_check.py", svc, "--breaks", b, "--test", "../gradlew -q test --tests '*DiscountPolicyTest'", "--json")[1]
    assert [x["result"] for x in json.loads(out)] == ["caught", "not caught"]
    i = json.loads(py("impact/scripts/service_map.py", "impact", shop, "--service", "order-service", "--diff", "main", "--json")[1])
    assert [(a["from"], a["verdict"]) for a in i["affected"]] == [("payment-service", "breaks: it reads totalAmount")]
    assert "BankGateway" in i["unresolved"][0]["at"]
