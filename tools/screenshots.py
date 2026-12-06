"""Full-page screenshots of every major page (DESIGN.md section 9). Usage: python tools/screenshots.py review/<date> [base-url]."""
import sys, pathlib
from playwright.sync_api import sync_playwright
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
B = sys.argv[2] if len(sys.argv) > 2 else "https://levimelo.github.io/pegasus-encyclopedia/"
pages = [("01-home",""),("02-systems","systems/"),("03-system-SIH","systems/SIH/"),("04-datasets","datasets/"),
 ("05-dataset-SIH.RD","datasets/SIH.RD/"),("06-subjects","subjects/"),("07-subject-facility","subjects/facility/"),
 ("08-columns","variables/"),("09-column-DIAG_PRINC","variables/DIAG_PRINC/"),("10-vocabularies","vocabularies/"),
 ("11-codes-I21.0","codes/?q=I21.0"),("12-linkages","links/"),("13-linkage-sih_admissions_to_sim","links/sih_admissions_to_sim/"),
 ("14-routes","routes/?from=SIH.RD&to=SIM.DO"),("19-join-matrix","connect/"),("20-systems-matrix","connect/systems/"),
 ("21-codes-dengue","codes/?q=dengue"),("22-pt-home","pt/"),("23-pt-dataset-SIM.DO","pt/datasets/SIM.DO/"),("24-finder-subject","datasets/?subject=patient"),("15-context","context/"),("16-guide","guide/"),("17-about","about/"),("18-editions","editions/")]
with sync_playwright() as p:
    b = p.chromium.launch()
    for scheme in ["light","dark"]:
        ctx = b.new_context(viewport={"width":1440,"height":900}, color_scheme=scheme)
        pg = ctx.new_page()
        for name, path in pages:
            if scheme=="dark" and name not in ("01-home","05-dataset-SIH.RD","14-routes"): continue
            pg.goto(B+path, wait_until="networkidle"); pg.wait_for_timeout(2500)
            h = pg.evaluate("document.documentElement.scrollHeight")
            pg.screenshot(path=str(out/f"{name}-{scheme}-top.png"))
            pg.screenshot(path=str(out/f"{name}-{scheme}-full.png"), full_page=True, clip={"x":0,"y":0,"width":1440,"height":min(h,6000)})
            print(name, scheme, h)
    # the narrow pass: a phone, light theme, the pages a reader opens first
    ctx = b.new_context(viewport={"width":390,"height":844}, color_scheme="light", device_scale_factor=2)
    pg = ctx.new_page()
    for name, path in pages:
        if name not in ("01-home","04-datasets","05-dataset-SIH.RD","11-codes-I21.0","13-linkage-sih_admissions_to_sim","19-join-matrix"): continue
        pg.goto(B+path, wait_until="networkidle"); pg.wait_for_timeout(2000)
        h = pg.evaluate("document.documentElement.scrollHeight")
        pg.screenshot(path=str(out/f"{name}-390-top.png"))
        pg.screenshot(path=str(out/f"{name}-390-full.png"), full_page=True, clip={"x":0,"y":0,"width":390,"height":min(h,5000)})
        print(name, 390, h)
    b.close()
