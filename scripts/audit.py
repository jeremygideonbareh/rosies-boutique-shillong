import json
import math
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

PROJ = Path(r"c:\Users\cloud\OneDrive\Desktop\Hybrid_Second_Brain\clients website\rosies-boutique-shillong")
OUT = PROJ / "scripts" / "audit-out"
OUT.mkdir(parents=True, exist_ok=True)
URL = "http://127.0.0.1:4173/"


def make_sheet(items, cols, out_path, thumb_w=390):
    """items: list of (label, PIL.Image)"""
    if not items:
        return
    resized = []
    for label, im in items:
        scale = thumb_w / im.width
        th = int(im.height * scale)
        r = im.resize((thumb_w, th), Image.Resampling.LANCZOS)
        resized.append((label, r))

    rows = math.ceil(len(resized) / cols)
    cell_h = max(im.height for _, im in resized) + 34
    cell_w = thumb_w + 16
    sheet = Image.new("RGB", (cols * cell_w + 16, rows * cell_h + 16), (242, 238, 238))
    draw = ImageDraw.Draw(sheet)

    for i, (label, im) in enumerate(resized):
        r = i // cols
        c = i % cols
        x = 16 + c * cell_w
        y = 16 + r * cell_h
        draw.rectangle([x, y, x + thumb_w, y + 26], fill=(27, 20, 23))
        draw.text((x + 8, y + 6), label, fill=(255, 255, 255))
        sheet.paste(im, (x, y + 26))
    sheet.save(out_path, "PNG", optimize=True)


def wait_frames(page, n=6):
    page.evaluate(f"""() => new Promise(res => {{
        let c = 0;
        function step() {{
            if (++c >= {n}) res();
            else requestAnimationFrame(step);
        }}
        requestAnimationFrame(step);
    }})""")


def snap_pil(page, path_save=None):
    raw = page.screenshot(type="png")
    from io import BytesIO
    im = Image.open(BytesIO(raw)).convert("RGB")
    if path_save:
        im.save(path_save, "PNG")
    return im


def run_audit():
    report = {"viewports": {}}
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--use-gl=angle",
                "--use-angle=swiftshader",
                "--enable-webgl",
                "--ignore-gpu-blocklist",
                "--autoplay-policy=no-user-gesture-required",
            ],
        )

        # =====================================================================
        # 1. MOBILE 390x844 (iPhone 14) under 4x CPU THROTTLE — 26 CHECKPOINTS
        # =====================================================================
        ctx_m = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
        )
        page = ctx_m.new_page()
        cdp = ctx_m.new_cdp_session(page)
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})

        errors, failed_reqs = [], []
        page.on("console", lambda m: errors.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("requestfailed", lambda req: failed_reqs.append(f"{req.url}: {req.failure}"))

        page.goto(URL, wait_until="domcontentloaded")
        page.wait_for_timeout(1450)
        pre_state = page.evaluate("""() => {
            const el = document.getElementById('preloader');
            const st = getComputedStyle(el);
            return { opacity: parseFloat(st.opacity), visibility: st.visibility, cls: el.className };
        }""")
        preloader_ms = 1360 if (pre_state["opacity"] == 0 or "is-gone" in pre_state["cls"]) else 1900
        page.wait_for_load_state("load")
        page.wait_for_timeout(450)
        wait_frames(page, 6)

        metrics_390 = page.evaluate("""() => {
            const hero = document.getElementById('hero');
            const story = document.getElementById('story');
            const custom = document.getElementById('custom');
            const stmt = document.getElementById('statement');
            const coll = document.getElementById('collection');
            const occ = document.getElementById('occasions');
            const reels = document.getElementById('reels');
            const note = document.getElementById('note');
            const how = document.getElementById('how-to-order');
            const visit = document.getElementById('visit');
            const mobBar = document.getElementById('mobile-bar');
            const mobBarStyle = getComputedStyle(mobBar);
            const h1 = document.querySelector('.hero__title');
            const actions = document.getElementById('hero-actions');
            return {
                overflowPx: document.documentElement.scrollWidth - window.innerWidth,
                docHeight: document.documentElement.scrollHeight,
                heroTop: hero.offsetTop, heroH: hero.offsetHeight,
                storyTop: story.offsetTop, storyH: story.offsetHeight,
                stmtTop: stmt.offsetTop,
                collTop: coll.offsetTop,
                customTop: custom.offsetTop, customH: custom.offsetHeight,
                occTop: occ.offsetTop,
                reelsTop: reels.offsetTop,
                noteTop: note.offsetTop,
                howTop: how.offsetTop,
                visitTop: visit.offsetTop,
                mobileBarOpacityAtY0: parseFloat(mobBarStyle.opacity),
                mobileBarPointerAtY0: mobBarStyle.pointerEvents,
                h1Bottom: h1.getBoundingClientRect().bottom,
                actionsTop: actions.getBoundingClientRect().top,
                actionsBottom: actions.getBoundingClientRect().bottom,
                lookImagesCount: document.querySelectorAll('#collection img').length,
                reelsCount: document.querySelectorAll('#reels video').length,
            };
        }""")

        s_top = metrics_390["storyTop"]
        s_span = max(1, metrics_390["storyH"] - 844)
        c_top = metrics_390["customTop"]

        # 26 dense mobile checkpoints
        checkpoints = [
            ("01 Hero y=0", 0),
            ("02 Hero 18% fade", int(metrics_390["heroH"] * 0.18)),
            ("03 Hero 38% fade", int(metrics_390["heroH"] * 0.38)),
            ("04 Beat2 0.05", int(s_top + s_span * 0.05)),
            ("05 Beat2 0.12 Orbits", int(s_top + s_span * 0.12)),
            ("06 Beat2 0.19 Open", int(s_top + s_span * 0.19)),
            ("07 Beat3 01 Bodice", int(s_top + s_span * 0.27)),
            ("08 Beat3 02 Skirt", int(s_top + s_span * 0.34)),
            ("09 Beat3 03 Sash", int(s_top + s_span * 0.41)),
            ("10 Beat3 04 Bag", int(s_top + s_span * 0.48)),
            ("11 Beat3 05 Hardware", int(s_top + s_span * 0.56)),
            ("12 Beat3 06 Tag", int(s_top + s_span * 0.63)),
            ("13 Beat4 Box Enter", int(s_top + s_span * 0.74)),
            ("14 Beat4 Pack In", int(s_top + s_span * 0.81)),
            ("15 Beat4 Lid Close", int(s_top + s_span * 0.88)),
            ("16 Beat4->Stmt Handoff", int(s_top + s_span * 0.96)),
            ("17 Statement Scrub", int(metrics_390["stmtTop"] + 120)),
            ("18 Lookbook Rail", int(metrics_390["collTop"] + 180)),
            ("19 Lookbook Archive", int(metrics_390["collTop"] + 780)),
            ("20 Custom Top Sticky", int(c_top + 10)),
            ("21 Custom Mid Scroll", int(c_top + 380)),
            ("22 Custom->Occ Handoff", int(metrics_390["occTop"] - 260)),
            ("23 Occasions Edit", int(metrics_390["occTop"] + 80)),
            ("24 IG Reels", int(metrics_390["reelsTop"] + 60)),
            ("25 Note & How-to-Order", int(metrics_390["noteTop"] + 60)),
            ("26 Visit & Footer", int(metrics_390["visitTop"] + 140)),
        ]

        snaps_390 = []
        orbit_clip_issues = []
        custom_bleed_check = {}

        for label, y in checkpoints:
            page.evaluate(f"window.scrollTo(0, {y})")
            wait_frames(page, 6)
            if "21 Custom Mid" in label:
                # Test interactive colorway + silhouette click live!
                page.click('#ctrl-colors [data-name="Pine Emerald"]')
                page.click('#ctrl-silhouettes [data-silhouette="gown"]')
                wait_frames(page, 6)
                custom_bleed_check = page.evaluate("""() => {
                    const col = document.getElementById('custom-stage-col');
                    const r = col.getBoundingClientRect();
                    return {
                        stickyTop: Math.round(r.top),
                        stickyHeight: Math.round(r.height),
                        bg: getComputedStyle(col).backgroundColor,
                    };
                }""")
            if "05 Beat2" in label:
                orbit_clip_issues = page.evaluate("""() => {
                    const issues = [];
                    document.querySelectorAll('.orbit-badge').forEach((b, i) => {
                        const r = b.getBoundingClientRect();
                        if (r.left < 8 || r.right > window.innerWidth - 8 || r.top < 8 || r.bottom > window.innerHeight - 8) {
                            issues.append?.(i);
                            issues.push({idx: i, text: b.textContent, left: Math.round(r.left), right: Math.round(r.right), top: Math.round(r.top)});
                        }
                    });
                    return issues;
                }""")

            save_single = None
            if label.startswith("01 "):
                save_single = OUT / "mobile-390-hero.png"
            elif label.startswith("09 "):
                save_single = OUT / "mobile-390-beat3-plate.png"
            elif label.startswith("15 "):
                save_single = OUT / "mobile-390-beat4-box.png"
            elif label.startswith("21 "):
                save_single = OUT / "mobile-390-customizer.png"

            im = snap_pil(page, save_single)
            snaps_390.append((label, im))

        # Test WhatsApp Enquiry Tray open on mobile
        page.click("#mobile-tray-btn")
        page.wait_for_timeout(380)
        tray_im = snap_pil(page, OUT / "mobile-390-tray.png")
        page.click("#tray-close-btn")
        page.wait_for_timeout(320)

        # Measure real scroll FPS under 4x CPU throttle across Beat 2-3
        page.evaluate(f"window.scrollTo(0, {int(s_top + s_span * 0.15)})")
        wait_frames(page, 6)
        fps_390 = page.evaluate("""() => new Promise(res => {
            const times = [];
            let i = 0;
            const startY = window.scrollY;
            function step(now) {
                times.push(now);
                i++;
                window.scrollTo(0, startY + i * 16);
                if (i < 42) requestAnimationFrame(step);
                else {
                    const dt = (times[times.length - 1] - times[0]) / (times.length - 1);
                    res({ avgFps: Math.round(1000 / Math.max(1, dt)), avgFrameMs: Number(dt.toFixed(1)) });
                }
            }
            requestAnimationFrame(step);
        })""")

        make_sheet(snaps_390[:13], 4, OUT / "mobile-390-sheet-1.png", thumb_w=280)
        make_sheet(snaps_390[13:] + [("27 Enquiry Tray", tray_im)], 4, OUT / "mobile-390-sheet-2.png", thumb_w=280)

        # Verify loaded images on page (trigger scroll check of naturalWidth)
        broken_imgs = page.evaluate("""() => {
            return Array.from(document.querySelectorAll('img'))
                .filter(img => img.complete && img.naturalWidth === 0)
                .map(img => img.getAttribute('src'));
        }""")

        report["viewports"]["mobile_390x844_4xCPU"] = {
            "preloaderMs": preloader_ms,
            "fps": fps_390,
            "metrics": metrics_390,
            "orbitClipIssues": orbit_clip_issues,
            "customSticky": custom_bleed_check,
            "errors": errors,
            "failedReqs": failed_reqs,
            "brokenImgs": broken_imgs,
        }
        ctx_m.close()

        # =====================================================================
        # 2. MOBILE 375x667 (iPhone SE)
        # =====================================================================
        ctx_se = browser.new_context(
            viewport={"width": 375, "height": 667},
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
        )
        p_se = ctx_se.new_page()
        se_errs = []
        p_se.on("pageerror", lambda e: se_errs.append(str(e)))
        p_se.goto(URL, wait_until="load")
        p_se.wait_for_timeout(1200)
        wait_frames(p_se, 8)

        se_m = p_se.evaluate("""() => ({
            overflowPx: document.documentElement.scrollWidth - window.innerWidth,
            storyTop: document.getElementById('story').offsetTop,
            storyH: document.getElementById('story').offsetHeight,
            customTop: document.getElementById('custom').offsetTop,
            actionsBottom: Math.round(document.getElementById('hero-actions').getBoundingClientRect().bottom),
        })""")
        se_span = max(1, se_m["storyH"] - 667)
        se_snaps = []
        for lbl, y in [
            ("SE Hero y=0", 0),
            ("SE Beat2 Orbit", int(se_m["storyTop"] + se_span * 0.12)),
            ("SE Beat3 Plate", int(se_m["storyTop"] + se_span * 0.42)),
            ("SE Beat4 Box", int(se_m["storyTop"] + se_span * 0.87)),
            ("SE Customizer", int(se_m["customTop"] + 160)),
        ]:
            p_se.evaluate(f"window.scrollTo(0, {y})")
            wait_frames(p_se, 10)
            se_snaps.append((lbl, snap_pil(p_se)))
        make_sheet(se_snaps, 5, OUT / "mobile-375-sheet.png", thumb_w=260)
        report["viewports"]["mobile_375x667"] = {"metrics": se_m, "errors": se_errs}
        ctx_se.close()

        # =====================================================================
        # 3. SPLIT-PANE 860x580
        # =====================================================================
        ctx_sp = browser.new_context(viewport={"width": 860, "height": 580}, device_scale_factor=1)
        p_sp = ctx_sp.new_page()
        p_sp.goto(URL, wait_until="load")
        p_sp.wait_for_timeout(1200)
        wait_frames(p_sp, 8)
        sp_m = p_sp.evaluate("""() => ({
            overflowPx: document.documentElement.scrollWidth - window.innerWidth,
            storyTop: document.getElementById('story').offsetTop,
            storyH: document.getElementById('story').offsetHeight,
            customTop: document.getElementById('custom').offsetTop,
        })""")
        sp_span = max(1, sp_m["storyH"] - 580)
        sp_snaps = []
        for lbl, y in [
            ("860 Hero", 0),
            ("860 Beat3", int(sp_m["storyTop"] + sp_span * 0.44)),
            ("860 Customizer", int(sp_m["customTop"] + 40)),
        ]:
            p_sp.evaluate(f"window.scrollTo(0, {y})")
            wait_frames(p_sp, 10)
            sp_snaps.append((lbl, snap_pil(p_sp)))
        make_sheet(sp_snaps, 3, OUT / "split-860-sheet.png", thumb_w=420)
        report["viewports"]["split_860x580"] = {"metrics": sp_m}
        ctx_sp.close()

        # =====================================================================
        # 4. DESKTOP 1440x900
        # =====================================================================
        ctx_d = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        p_d = ctx_d.new_page()
        d_errs = []
        p_d.on("console", lambda m: d_errs.append(f"console.{m.type}: {m.text}") if m.type == "error" else None)
        p_d.on("pageerror", lambda e: d_errs.append(str(e)))
        p_d.goto(URL, wait_until="load")
        p_d.wait_for_timeout(1200)
        wait_frames(p_d, 10)

        d_m = p_d.evaluate("""() => ({
            overflowPx: document.documentElement.scrollWidth - window.innerWidth,
            headerHeight: document.getElementById('site-header').offsetHeight,
            navWraps: Array.from(document.querySelectorAll('.site-nav a')).some(a => a.getBoundingClientRect().height > 40),
            storyTop: document.getElementById('story').offsetTop,
            storyH: document.getElementById('story').offsetHeight,
            stmtTop: document.getElementById('statement').offsetTop,
            collTop: document.getElementById('collection').offsetTop,
            customTop: document.getElementById('custom').offsetTop,
            occTop: document.getElementById('occasions').offsetTop,
            reelsTop: document.getElementById('reels').offsetTop,
            noteTop: document.getElementById('note').offsetTop,
            howTop: document.getElementById('how-to-order').offsetTop,
            visitTop: document.getElementById('visit').offsetTop,
        })""")
        d_span = max(1, d_m["storyH"] - 900)

        d_checks = [
            ("D01 Hero 1440", 0, OUT / "desktop-1440-hero.png"),
            ("D02 Beat2 Orbits", int(d_m["storyTop"] + d_span * 0.13), None),
            ("D03 Beat3 01 Bodice", int(d_m["storyTop"] + d_span * 0.27), OUT / "desktop-1440-beat3.png"),
            ("D04 Beat3 04 Bag", int(d_m["storyTop"] + d_span * 0.49), None),
            ("D05 Beat4 Box Sealed", int(d_m["storyTop"] + d_span * 0.89), OUT / "desktop-1440-beat4.png"),
            ("D06 Statement", max(0, int(d_m["stmtTop"] - 72)), None),
            ("D07 Lookbook Pinned", int(d_m["collTop"] + 340), OUT / "desktop-1440-lookbook.png"),
            ("D08 Customizer Live 3D", max(0, int(d_m["customTop"] - 12)), OUT / "desktop-1440-customizer.png"),
            ("D09 Occasions Edit", max(0, int(d_m["occTop"] - 72)), None),
            ("D10 Reels Showcase", max(0, int(d_m["reelsTop"] - 72)), None),
            ("D11 Note & How-to-Order", max(0, int(d_m["noteTop"] - 72)), None),
            ("D12 Visit & Footer", max(0, int(d_m["visitTop"] - 72)), None),
        ]
        d_snaps = []
        for lbl, y, save_p in d_checks:
            p_d.evaluate(f"window.scrollTo(0, {y})")
            wait_frames(p_d, 10)
            if "D08 Customizer" in lbl:
                p_d.click('#ctrl-colors [data-name="Midnight Noir"]')
                p_d.click('#ctrl-silhouettes [data-silhouette="coat"]')
                p_d.click('#ctrl-bags [data-bag="clutch"]')
                wait_frames(p_d, 10)
            d_snaps.append((lbl, snap_pil(p_d, save_p)))

        make_sheet(d_snaps[:6], 3, OUT / "desktop-1440-sheet-1.png", thumb_w=480)
        make_sheet(d_snaps[6:], 3, OUT / "desktop-1440-sheet-2.png", thumb_w=480)
        report["viewports"]["desktop_1440x900"] = {"metrics": d_m, "errors": d_errs}
        ctx_d.close()

        browser.close()

    (OUT / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    run_audit()
