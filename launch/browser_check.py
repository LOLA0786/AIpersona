"""Optional Playwright check of the portable build with a fictional customer export."""

import datetime
import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch(
        executable_path=os.environ.get("CHROMIUM_BIN"), headless=True
    )
    p = b.new_page(viewport={"width": 1130, "height": 900})
    p.set_default_timeout(12000)
    p.clock.set_fixed_time(datetime.datetime.fromisoformat("2029-12-01T00:00:00+00:00"))
    errors = []
    network = []
    p.on("pageerror", lambda error: errors.append(str(error)))
    p.on(
        "request", lambda r: network.append(r.url) if r.url.startswith("http") else None
    )

    def save(label):
        with p.expect_download() as dl:
            p.get_by_text(label, exact=True).click()
        return Path(dl.value.path()).read_text()

    def file(i, txt, name="test.csv"):
        p.locator("input[type=file]").nth(i).set_input_files(
            {"name": name, "mimeType": "text/csv", "buffer": txt.encode()}
        )

    p.goto(Path("dist/launch.html").resolve().as_uri())
    p.get_by_text("Use your data →").click()
    for label, value in [
        ("Product code", "LILY"),
        ("Launch date", "2030-01-10"),
        ("Expected variable", "849"),
        ("Full-price kept order", "10"),
        ("Assumed coupon", "25"),
    ]:
        p.get_by_label(label).fill(value)
    assert "The cap is too low" in p.inner_text("body")
    p.get_by_label("Coupon + contact cap").fill("67032")
    p.get_by_label("Audience to test").select_option("interest")
    p.get_by_text("441 pairs per group").wait_for()
    assert "16.00%" in p.inner_text("body")
    a = (
        save("Download audience template ↓").splitlines()[0]
        + "\n"
        + "\n".join(f"Q{50000 + i},1,kit,1,1,0" for i in range(1000))
    )
    o = (
        save("Download orders template ↓").splitlines()[0]
        + "\n"
        + "\n".join(
            f"Q{50000 + i},O{i},2025-01-10,2025-01-23,kept,cod,0" for i in range(500)
        )
    )
    file(0, a)
    file(1, o)
    p.locator("input[type=checkbox]").check()
    p.get_by_text("Review audience").click()
    p.get_by_text("Randomise and freeze plan").click()
    blob = save("Save plan JSON ↓")
    plan = json.loads(blob)
    csv = save("Assignments CSV ↓")
    assert "REHEARSAL" not in csv and csv.count(",PILOT") == 882
    out = save("Outcomes template ↓")
    rows = [out.splitlines()[0]]
    for i, row in enumerate(out.splitlines()[1:]):
        arm = plan["people"][i]["arm"]
        assert (arm == "coupon") == bool(i % 2)
        filled = (
            ("kept,1,prepaid,150,849" if i % 2 else "kept,8,prepaid,0,849")
            if i // 2 < (132 if i % 2 else 44)
            else "none,,,0,0"
        )
        rows.append(row[:-4] + filled)
    p.clock.set_fixed_time(datetime.datetime.fromisoformat("2030-03-01T00:00:00+00:00"))
    p.reload()
    p.get_by_text("Open plan", exact=True).click()
    file(0, blob, "save.json")
    p.get_by_role("button", name="Open plan →").click()
    p.get_by_text("Reconcile every assignment").wait_for()
    file(0, "\n".join(rows))
    p.locator("input[type=checkbox]").check()
    p.get_by_text("Calculate contribution →").click()
    p.get_by_text("Retest the coupon in one group.").wait_for()
    r = json.loads(save("Export report ↓"))
    assert not r["demo"] and r["id"] == plan["id"]
    assert len(r["rows"]) == 1 and r["rows"][0]["action"] == "coupon"
    g = r["rows"][0]
    assert g["full"]["net"] == 100 * (44 * 650 - 441) and g["coupon"]["net"] == 100 * (
        132 * 500 - 441
    )
    print("Verified 882 fictional assignments and reconciled both totals.")
    assert not errors and not network
    b.close()
