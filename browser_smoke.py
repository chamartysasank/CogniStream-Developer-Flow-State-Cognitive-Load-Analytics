"""Optional real-browser smoke test. Run after START_LOCAL or run_server.py.

Install playwright separately and run playwright install chromium,
or set CHROMIUM_EXECUTABLE to an existing browser executable.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

def main():
    url=os.getenv("COGNI_BROWSER_URL","http://127.0.0.1:8000")
    screens=Path(os.getenv("COGNI_SCREENSHOTS","docs/screenshots"))
    screens.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        options={"headless":True,"args":["--no-sandbox","--disable-dev-shm-usage"]}
        if os.getenv("CHROMIUM_EXECUTABLE"):
            options["executable_path"]=os.environ["CHROMIUM_EXECUTABLE"]
            if os.getenv("COGNI_SINGLE_PROCESS"):
                options["args"]+=["--no-zygote","--single-process"]
        browser=p.chromium.launch(**options)
        page=browser.new_page(viewport={"width":1440,"height":1000},accept_downloads=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.goto(url,wait_until="networkidle")
        page.get_by_text("Observed IDE time",exact=True).first.wait_for(timeout=15000)
        page.screenshot(path=str(screens/"01_Overview.png"),full_page=True)
        names=["Flow analysis","Interruptions","Work patterns","Scenario lab","Data operations","Metric guide"]
        for i,name in enumerate(names,2):
            page.get_by_role("button",name=name,exact=True).click()
            expect(page.locator("h1")).to_have_text(name)
            page.wait_for_timeout(200)
            page.screenshot(path=str(screens/f"{i:02d}_{name.replace(' ','_')}.png"),full_page=True)
        page.get_by_role("button",name="Overview",exact=True).click()
        with page.expect_response(lambda r:"/api/analytics?" in r.url and "team=Atlas" in r.url):
            page.locator("select").nth(0).select_option("Atlas")
        expect(page.get_by_text("8 synthetic developers · selected period")).to_be_visible()
        with page.expect_response(lambda r:"/api/analytics?" in r.url and "threshold=120" in r.url):
            page.locator("select").nth(2).select_option("120")
        expect(page.get_by_text("blocks ≥ 120 min",exact=False)).to_be_visible()
        with page.expect_response(lambda r:"/api/analytics?" in r.url and "days=7" in r.url):
            page.locator("select").nth(1).select_option("7")
        expect(page.locator(".update-status")).to_have_count(0)
        page.get_by_role("button",name="Scenario lab",exact=True).click()
        before=page.locator(".scenario-result strong").inner_text()
        page.get_by_role("button",name="60%",exact=True).click()
        after=page.locator(".scenario-result strong").inner_text()
        assert before!=after,(before,after)
        with page.expect_download() as download:
            page.get_by_role("link",name="Export CSV").click()
        assert download.value.suggested_filename.endswith(".csv")
        page.get_by_role("button",name="Reset",exact=True).click()
        expect(page.locator(".update-status")).to_have_count(0)
        page.get_by_role("button",name="Overview",exact=True).click()
        page.set_viewport_size({"width":390,"height":844})
        page.wait_for_timeout(300)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"),"Mobile page overflows viewport"
        page.screenshot(path=str(screens/"08_Mobile.png"),full_page=True)
        page.get_by_role("button",name="Open navigation").click()
        page.get_by_role("button",name="Work patterns",exact=True).click()
        expect(page.locator("h1")).to_have_text("Work patterns")
        assert not errors,errors
        browser.close()
    print("PASS: 7 pages, team/date/threshold filters, scenario controls, CSV download, mobile navigation; no page errors.")

if __name__=="__main__":main()
