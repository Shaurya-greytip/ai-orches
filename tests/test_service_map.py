"""service_map.py: every kind of link is found, and what cannot be resolved is said, never dropped."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/impact/scripts/service_map.py"
spec = importlib.util.spec_from_file_location("service_map", SCRIPT)
sm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sm)


def put(root, files):
    for name, text in files.items():
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)


def run(root, *args):
    r = subprocess.run([sys.executable, str(SCRIPT), *args[:1], str(root), *args[1:], "--json"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def links(m, kind=None):
    return {(l["from"], l["to"], l["what"]) for l in m["links"] if kind in (None, l["kind"])}


@pytest.fixture
def shop(tmp_path):
    import shutil
    dst = tmp_path / "shop"
    shutil.copytree(ROOT / "examples/shop", dst, ignore=shutil.ignore_patterns("build", ".gradle", ".service-map"))
    return dst


def test_sample_shop_links(shop):
    m = run(shop, "scan")
    assert links(m) == {
        ("payment-service", "order-service", "GET /orders/{}"),
        ("payment-service", "order-service", "order.created"),
        ("report-service", "order-service", "orders"),
        ("order-service", "report-service", "orders"),
        ("report-service", "payment-service", "GET /payments/due/{}"),
        ("order-service", "shop-common", "shop-common 1.4.0"),
        ("payment-service", "shop-common", "shop-common 1.4.0"),
        ("report-service", "shop-common", "shop-common 1.2.0"),
    }
    un = [u for s in m["services"] for u in s["unresolved"]]
    assert len(un) == 1 and "BankGateway.java" in un[0]["at"]


def test_field_rename_breaks_the_reader_and_the_table_user(shop):
    r = run(shop, "impact", "--service", "order-service", "--endpoint", "GET /orders/{id}", "--field", "totalAmount", "--table", "orders")
    v = {(a["from"], a["kind"]): a["verdict"] for a in r["affected"]}
    assert v[("payment-service", "REST")] == "breaks: it reads totalAmount"
    assert "total_amount" in v[("report-service", "table")]
    r = run(shop, "impact", "--service", "order-service", "--endpoint", "GET /orders/{id}", "--field", "customer")
    assert "does not read customer" in r["affected"][0]["verdict"]


def git(repo, *a):
    subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@t", *a], check=True, capture_output=True)


def test_diff_finds_the_renamed_field_and_deleted_endpoint(shop):
    svc = shop / "order-service"
    git(svc, "init", "-qb", "main")
    git(svc, "add", "-A")
    git(svc, "commit", "-qm", "x")
    f = svc / "src/main/java/com/acme/shop/order/OrderResponse.java"
    f.write_text(f.read_text().replace("totalAmount", "total"))
    r = run(shop, "impact", "--service", "order-service", "--diff", "main")
    assert r["changed"]["fields"] == ["totalAmount"]
    assert "breaks: it reads totalAmount" in [a["verdict"] for a in r["affected"]]
    git(svc, "checkout", "-q", ".")
    f = svc / "src/main/java/com/acme/shop/order/OrderController.java"
    t = f.read_text()
    i = t.index('    @GetMapping("/{id}")')
    f.write_text(t[:i] + "}\n")
    r = run(shop, "impact", "--service", "order-service", "--diff", "main")
    assert r["changed"]["removed endpoints"] == ["GET /orders/{}"]
    assert "breaks: the endpoint is gone" in [a["verdict"] for a in r["affected"]]


POM = """<project><parent><groupId>org.x</groupId><artifactId>p</artifactId></parent>
<groupId>com.acme</groupId><artifactId>{a}</artifactId><properties><lib.version>2.1</lib.version></properties>
<dependencies>{d}</dependencies></project>"""


@pytest.fixture
def maven(tmp_path):
    dep = "<dependency><groupId>com.acme</groupId><artifactId>core-lib</artifactId><version>${lib.version}</version></dependency>"
    put(tmp_path, {
        "core-lib/pom.xml": POM.format(a="core-lib", d=""),
        "stock-service/pom.xml": POM.format(a="stock-service", d=dep),
        "stock-service/src/main/resources/application.properties": "spring.application.name=stock\nserver.port=9001\nserver.servlet.context-path=/stock-api\nq.name=stock.low\n",
        "stock-service/src/main/java/a/Paths.java": 'package a; public class Paths { public static final String BASE = "/v1/stock"; }',
        "stock-service/src/main/java/a/StockController.java": """package a;
            // @GetMapping("/old") is only a comment
            @RestController @RequestMapping(Paths.BASE)
            public class StockController {
              @RequestMapping(value = {"/{sku}", "/by-sku/{sku}"}, method = RequestMethod.GET) public Stock get(@PathVariable String sku) { return null; }
              @PutMapping(path = "/{sku}") public void put() { }
            }""",
        "stock-service/src/main/java/a/Sender.java": """package a; public class Sender { RabbitTemplate rabbit; @Value("${q.name}") private String queue;
            void go(Object o) { rabbit.convertAndSend("stock.exchange", queue, o); } }""",
        "web/pom.xml": POM.format(a="web", d=""),
        "web/src/main/resources/application.yml": "stock:\n  url: http://localhost:9001   # local\n---\nother: 1\n",
        "web/src/main/java/b/A.java": """package b; public class A { @Value("${stock.url}") String base; RestTemplate restTemplate; java.util.Map<String, String> m;
            void a(String sku) { restTemplate.getForObject(base + "/stock-api/v1/stock/" + sku, String.class); m.put("k", "v"); }
            void b(String u) { restTemplate.getForObject(u, String.class); } }""",
        "web/src/main/java/b/W.java": """package b; public class W { WebClient c = WebClient.builder().baseUrl("http://stock").build();
            void w(String s) { c.put().uri(b -> b.path("/v1/stock/{s}").build(s)).retrieve(); } }""",
        "web/src/main/java/b/L.java": """package b; public class L { @RabbitListener(queues = "stock.low") void on(String s) { }
            @KafkaListener(topics = "#{@names.topic}") void k(String s) { } }""",
        "web/src/main/java/b/StockApi.java": 'package b; @HttpExchange("/v1/stock") public interface StockApi { @GetExchange("/by-sku/{x}") String one(String x); }',
    })
    return tmp_path


def test_maven_rabbit_webclient_and_constants(maven):
    m = run(maven, "scan")
    got = links(m)
    assert ("stock-service", "core-lib", "core-lib 2.1") in got
    assert ("web", "stock-service", "stock.low") in got
    assert ("web", "stock-service", "GET /v1/stock/{}") in got
    assert ("web", "stock-service", "PUT /v1/stock/{}") in got
    assert ("web", "stock-service", "GET /v1/stock/by-sku/{}") in got
    likely = [l for l in m["links"] if l["via"] == "@HttpExchange"]
    assert likely[0]["sure"].startswith("likely")
    un = [u["text"] for s in m["services"] for u in s["unresolved"]]
    assert any(u.strip() == "u" for u in un) and any("names.topic" in u for u in un)
    assert not any("old" in e["path"] for s in m["services"] for e in s["endpoints"])


def test_same_table_name_in_other_database_is_only_likely(tmp_path):
    for n, db in (("a", "one"), ("b", "two")):
        put(tmp_path, {f"{n}/build.gradle": "", f"{n}/src/main/resources/application.yml": f"spring:\n  datasource:\n    url: jdbc:h2:mem:{db}\n",
                       f"{n}/src/main/resources/db/V1.sql": "-- from nothing\ncreate table if not exists app.users (id int);\n"})
    m = run(tmp_path, "scan")
    assert {l["what"] for l in m["links"]} == {"users"}
    assert all(l["sure"].startswith("likely") for l in m["links"])


def test_jpql_and_ctes_are_not_tables(tmp_path):
    put(tmp_path, {"a/build.gradle": "", "a/src/main/java/R.java": '''interface R {
        @Query("select o from OrderEntity o") java.util.List<Object> all();
        String S = "with recent as (select * from real_table) select * from recent";
        String T = "select a from b for update skip locked"; }'''})
    m = run(tmp_path, "scan")
    assert {t["name"] for t in m["services"][0]["tables"]} == {"real_table", "b"}


def test_never_writes_inside_a_service(shop):
    before = {p: p.stat().st_mtime for p in shop.rglob("*") if p.is_file()}
    run(shop, "scan")
    new = {p.relative_to(shop).parts[0] for p in shop.rglob("*") if p.is_file() and p not in before}
    assert new == {".service-map"}
    assert all(p.stat().st_mtime == t for p, t in before.items())


def test_none_found_is_not_no_impact(tmp_path):
    put(tmp_path, {"a/build.gradle": ""})
    r = subprocess.run([sys.executable, str(SCRIPT), "impact", str(tmp_path), "--topic", "x"], capture_output=True, text=True)
    assert "None found" in r.stdout and "not proof" in r.stdout and "no impact" not in r.stdout.lower()
