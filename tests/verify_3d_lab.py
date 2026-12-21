"""Exercise the NEXUS-H1 lab with installed Google Chrome and Playwright.

Run 'python tests/verify_3d_lab.py' from the repository. The optional HTML
argument allows the same suite to run on the instructor's local source.
"""
import hashlib
import json
import sys
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

DEFAULT = Path(__file__).resolve().parents[1] / "3d-lab/index.html"


@contextmanager
def serve(content, errors):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def log_error(self, *args):
            errors.append(str(args))

        def do_GET(self):
            if self.path.split("?")[0] != "/3d-lab/":
                return self.send_error(404)
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/3d-lab/"
        finally:
            server.shutdown()
            thread.join()


def observe(page, errors):
    page.on("pageerror", lambda e: errors.append(str(e)[:180]))
    page.on("console", lambda m: errors.append(m.text[:180])
            if m.type == "error" or "Content Security Policy" in m.text else None)
    page.on("requestfailed", lambda r: errors.append(str(r.failure)))
    page.on("response", lambda r: errors.append(r.status) if r.status >= 400 else None)


def layout(p):
    overflow = p.evaluate("""() => Math.max(0, ...[document.documentElement, document.body,
        ...document.querySelectorAll('.topbar,.workspace,.panel,.mobile-tabs,.console-log')]
        .map(el => el.scrollWidth - el.clientWidth))""")
    assert overflow == 0, overflow
    assert p.evaluate("""() => Array.from(document.querySelectorAll('.topbar button, .topbar select'))
        .every(x=>x.getBoundingClientRect().right<=innerWidth)""")


def start(p, code=None):
    p.evaluate("""code => {
        if (code !== null) document.querySelector('#code-editor').value = code;
        document.querySelector('#btn-clear-log').click();
        document.querySelector('#btn-run-code').click();
    }""", code)


def complete(p, expected="DONE", timeout=15000):
    p.wait_for_function("""() => Array.from(document.querySelectorAll('.log-tag'))
          .some(x=>['[DONE]','[ERROR]'].includes(x.textContent))""", timeout=timeout)
    result = p.locator("#console-log").text_content()
    assert p.locator(".log-tag").last.text_content() == f"[{expected}]", result[-600:]
    assert p.locator("iframe").count() == 0
    return result


def select(p, n):
    p.select_option("#lesson-select", f"L{n:02}")
    assert p.locator("#editor-filename").text_content().startswith(f"lesson_{n:02}_")
    p.evaluate("document.querySelector('#param-speed').value = 2.5")


def lesson_runs(p):
    models = set()
    for n in range(1, 29):
        select(p, n)
        models.add(p.locator("#robot-spec-title").text_content())
        start(p)
        log = complete(p)
        assert "[ERROR]" not in log
        expected = "false" if n in (11, 13, 17, 19, 23, 26) else "true"
        assert p.get_attribute("#script-result", "data-state") == expected, (n, log)
        assert log.count("[RESULT]") == 1 and expected in log.split("[RESULT]")[1]
        assert p.locator("#lesson-check").text_content().startswith("샘플 조건 · ")
        if n in (1, 25, 28):
            assert log.index("[GRASP]") < log.index("[PLACE]")
            assert p.locator("#tel-cup").text_content().startswith("ZONE B")
        if n == 13:
            assert log.count("[INTERLOCK]") == 2 and "제한 2건" in log
            assert "제한 2건" in p.locator("#interlock-text").text_content()
        if n == 19:
            assert "NO-GO" in log
        if n == 4:
            assert "총 4개" in log
        if n == 17:
            assert "24ms/step → 예산 초과" in log
    assert len(models) == 28
    return len(models)


def check_inputs(p):
    for code, expected in (("true", "true"), ("false;", "false"), ("return false;", "false"),
                           ("return await robot.isCupAt('zone_a');", "true"),
                           ("return await robot.isCupAt('zone_b');", "false")):
        start(p, code)
        assert expected in complete(p).split("[RESULT]")[1]
        assert p.get_attribute("#script-result", "data-state") == expected
    start(p, "robot.log('true')")
    assert "[RESULT]" not in complete(p)
    assert p.locator("#script-result").text_content() == "반환값 없음"
    for code in (
        "return 'false'", "return 0", "return null", "return await robot.isCupAt('unknown')",
        "robot.detachCup('zone_b')", "robot.detachCup('unknown')", "robot.attachCup()",
        "await robot.moveJoints({headYaw:NaN})", "await robot.moveJoints({constructor:30})",
        "await robot.wait(Infinity)", "await robot.grip(10,{forceLimitN:-1})",
        "await robot.moveJoints({rKnee:1},-1)", "await robot.lookAt('???')",
        "throw null", "const x = ", "", "params.force=999", "document.title='invalid'"
    ):
        start(p, code)
        log = complete(p, "ERROR")
        assert "[DONE]" not in log and "[PLACE]" not in log
        assert p.get_attribute("#script-result", "data-state") == "error" and "[RESULT]" not in log
        assert "NaN" not in p.locator("#tel-r").text_content()
    start(p, "throw {toString(){throw new Error('invalid message')}}")
    assert "문자로 변환" in complete(p, "ERROR")
    start(p, "for (let i=0; i<1501; i++) robot.log(i)")
    assert "1,500" in complete(p, "ERROR")
    start(p, "robot.wait(0.1).then(()=>robot.moveJoints({headYaw:10},0.15));")
    complete(p)
    assert p.input_value("#num-headYaw") == "10"
    start(p, "robot.moveJoints({waistPitch:70,rKnee:-30,pelvisY:2,headPitch:60},0);robot.log('end')")
    assert complete(p).count("[INTERLOCK]") == 4
    assert p.input_value("#num-headPitch") == "40"
    p.evaluate("""() => ['hz','chunk','force','speed'].forEach((id,i) =>
        document.querySelector('#param-'+id).value=[999,-1,0,9][i])""")
    start(p, "robot.log([params.hz,params.chunk,params.force,params.speed].join('/'))")
    assert "120/1/2/2.5" in complete(p)


def check_sample_edits(p):
    cases = [
        (3, "bins = 256", "bins = 65536", "true", "0.002747°/bin"),
        (9, "0.7, swingSec = 0.3, resetSec = 0.75", "0.23, swingSec = 0.46, resetSec = 0.93", "true", "3.00초"),
        (14, "consentGranted = true", 'consentGranted = "false"', "error", "불리언"),
        (15, "6.안전/거버넌스", "6.", "false", "빠짐없이"),
        (15, "6.안전/거버넌스", "6.비전/센서", "false", "빠짐없이"),
        (17, "int4Ms = 24", "int4Ms = 41.7", "false", "41.667ms/step"),
        (19, "maxForceN = 10", "maxForceN = NaN", "error", "허용 기준"),
        (20, "kvGB = 1.1", "kvGB = 1.504", "false", "0.004GB 초과"),
        (22, "successRate = 0.90", "successRate = 90", "error", "0~1"),
        (22, "successRate = 0.90", "successRate = 0.84999", "false", "84.999%"),
        (22, "successRate = 0.90", "successRate = 0.85", "true", "85.0%"),
        (23, "rates = [92, 89, 81]", "rates = []", "error", "한 건 이상"),
        (28, 'robot.detachCup("zone_b");', "", "false", "거짓")
    ]
    for n, marker, replacement, state, text in cases:
        select(p, n)
        if n == 17:
            p.evaluate("document.querySelector('#param-hz').value = 24")
        code = p.input_value("#code-editor")
        assert code.count(marker) == 1, (n, marker)
        start(p, code.replace(marker, replacement))
        log = complete(p, "ERROR" if state == "error" else "DONE")
        assert p.get_attribute("#script-result", "data-state") == state and text in log, (n, log)
        assert ("[RESULT]" in log) == (state != "error")
    return len(cases)


def check_editor_policy(p):
    restricted = ("window", "document", "location", "fetch", "importScripts", "Worker",
                  "WebSocket", "indexedDB", "navigator", "XMLHttpRequest", "localStorage",
                  "self", "URL", "Blob", "HTMLAnchorElement", "download")
    for name in restricted:
        start(p, f"return typeof {name} === 'function';")
        log = complete(p, "ERROR")
        assert "코드 제한" in log and "[RESULT]" not in log
    for statement in (
        'return /lab/.test("lab");',
        'await fetch("data:text/plain,lab");',
        'const link = document.createElement("a"); link.download = "lab.txt";',
        'window.open("about:blank");',
        'await import("data:text/javascript,export default 1");',
        'robot.log("ready"); return typeof navigator === "object";'
    ):
        start(p, statement)
        log = complete(p, "ERROR")
        assert "코드 제한" in log and "[USER]" not in log and "[DONE]" not in log
    start(p, "robot.log('<b>lab</b>'); return true;")
    assert "<b>lab</b>" in complete(p) and not p.locator(".log-msg b").count()
    assert p.locator("script[src*='three.min.js']").get_attribute("integrity").startswith("sha512-")
    assert p.evaluate("""() => {
        const t = new DataTransfer();
        t.setData("text/uri-list", "about:blank");
        const f = new DataTransfer();
        f.items.add(new File(["lab"], "lab.txt", {type:"text/plain"}));
        const area = document.getElementById("code-editor");
        return [t,f].every(dataTransfer => ["dragover","drop"].every(type =>
          !area.dispatchEvent(new DragEvent(type, {bubbles:true,cancelable:true,dataTransfer}))));
    }""")
    assert "파일과 링크" in p.locator("#console-log").text_content()
    return len(restricted) + 6


def check_controls(p):
    select(p, 13)
    for selector in ("[data-preset]", "#btn-resume-auto", "#btn-reset-all", "#btn-load-sample"):
        start(p, "await robot.wait(30); return true;")
        assert p.locator("#script-result").text_content() == "실행 중"
        p.evaluate("s => document.querySelector(s).click()", selector)
        assert p.locator("#script-result").text_content() == "판정 대기"
        assert not p.locator("iframe").count()
        assert p.locator("#mode-badge").text_content() == "AUTO"
    start(p, "return true")
    complete(p)
    p.locator("#code-editor").fill("return false;")
    assert p.get_attribute("#script-result", "data-state") == "edited"
    start(p)
    assert "false" in complete(p)
    p.evaluate("document.querySelector('#btn-load-sample').click()")
    assert p.locator("#script-result").text_content() == "판정 대기"
    start(p, "await robot.wait(1); return true;")
    p.locator("#code-editor").fill("return false;")
    assert "[EDIT]" in complete(p)
    assert p.get_attribute("#script-result", "data-state") == "edited"
    start(p)
    assert "false" in complete(p)
    p.dispatch_event("#param-force", "input")
    assert p.get_attribute("#script-result", "data-state") == "edited"
    p.evaluate("document.querySelector('#param-speed').value=1")
    start(p, "await robot.moveJoints({headYaw:62},1.4);await robot.wait(0.4);robot.log('resumed')")
    p.wait_for_function("Number(document.querySelector('#num-headYaw').value)>0")
    p.evaluate("document.querySelector('#btn-script-pause').click()")
    frozen = p.input_value("#num-headYaw")
    p.wait_for_timeout(650)
    assert p.input_value("#num-headYaw") == frozen
    assert "resumed" not in p.locator("#console-log").text_content()
    p.evaluate("document.querySelector('#btn-script-pause').click()")
    assert "resumed" in complete(p)
    assert p.locator("#btn-play-pause").text_content() == "자동 재생"
    start(p, "await robot.wait(0.45);robot.log('old')")
    p.evaluate("document.querySelector('#btn-script-pause').click()")
    p.wait_for_timeout(650)
    assert "old" not in p.locator("#console-log").text_content()
    p.evaluate("document.querySelector('#btn-stop-code').click()")
    assert "[STOP]" in p.locator("#console-log").text_content()
    assert p.locator("#script-result").text_content() == "실행 중단"
    assert "제한" not in p.locator("#interlock-text").text_content()
    start(p, "while(true){}")
    p.wait_for_timeout(350)
    p.evaluate("document.querySelector('#btn-stop-code').click()")
    assert not p.locator("iframe").count()
    start(p, "await robot.wait(0.4);throw new Error('stale')")
    select(p, 2)
    p.wait_for_timeout(600)
    assert "stale" not in p.locator("#console-log").text_content()
    assert p.locator("#mode-badge").text_content() == "AUTO"
    assert p.locator("#script-result").text_content() == "판정 대기"


def verify(file):
    errors = []
    body = file.read_bytes()
    summary = {"sha256": hashlib.sha256(body).hexdigest()}
    with sync_playwright() as pw, serve(body, errors) as http:
        browser = pw.chromium.launch(channel="chrome")
        summary["chrome"] = browser.version
        for url, key in [(file.as_uri(), "file"), (http, "http")]:
            page = browser.new_page(viewport={"width":1440,"height":900})
            observe(page, errors)
            page.on("download", lambda _: errors.append("Unexpected download"))
            page.on("popup", lambda _: errors.append("Unexpected popup"))
            page.on("websocket", lambda _: errors.append("Unexpected socket"))
            page.goto(url+"?lesson=constructor")
            assert page.input_value("#lesson-select") == "L01"
            page.goto(url+"?lesson=L28")
            assert page.input_value("#lesson-select") == "L28"
            assert page.locator("#canvas-container canvas").is_visible()
            layout(page)
            for toggle in ("gaze","table","grid"):
                button = page.locator("#tog-"+toggle)
                button.click()
                assert "active" not in button.get_attribute("class").split()
                button.click()
                assert "active" in button.get_attribute("class").split()
            page.set_viewport_size({"width":375,"height":812})
            for view, target in [("left",".panel-left"), ("center",".viewport-wrap"), ("right",".panel-right")]:
                page.locator(f'.mobile-tab[data-view="{view}"]').click()
                assert page.locator(target).is_visible()
                assert page.locator(".viewport-wrap").is_visible() == (view == "center")
                layout(page)
            check_controls(page)
            check_inputs(page)
            summary["restricted_cases_passed"] = check_editor_policy(page)
            if key == "http":
                summary["lessons_passed"] = lesson_runs(page)
                summary["sample_edits_passed"] = check_sample_edits(page)
            else:
                select(page, 28)
                start(page)
                assert "[PLACE]" in complete(page)
            layout(page)
            page.close()
            assert not errors, errors
            summary[key] = "PASS"
        browser.close()
    assert not errors, errors
    return summary


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so that assertions are enabled.")
    print(json.dumps(verify(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else DEFAULT)))
