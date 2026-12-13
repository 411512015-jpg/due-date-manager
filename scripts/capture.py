"""截取到期日總管的成品畫面，供簡報使用。"""

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)

URL = "https://411512015-jpg.github.io/due-date-manager/"

SAMPLE_JS = """
document.getElementById('btnSample').click();
"""

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 900},
                            device_scale_factor=2)
    page.goto(URL, wait_until="networkidle")

    # 1. 空狀態（乾淨）
    page.evaluate("localStorage.clear(); location.reload()")
    page.wait_for_load_state("networkidle")
    page.screenshot(path=str(SHOTS / "site-empty.png"))

    # 2. 載入範例後的完整畫面
    page.evaluate(SAMPLE_JS)
    page.wait_for_timeout(300)
    page.screenshot(path=str(SHOTS / "site-full.png"), full_page=True)

    # 3. 打字中的新增欄位（近拍）
    page.fill("#addInput", "房租 每月5號 8500")
    page.screenshot(path=str(SHOTS / "site-typing.png"),
                    clip={"x": 0, "y": 0, "width": 1280, "height": 420})

    # 4. 錯誤提示
    page.fill("#addInput", "沒有日期的東西")
    page.click(".btn-primary")
    page.wait_for_timeout(200)
    page.screenshot(path=str(SHOTS / "site-error.png"),
                    clip={"x": 0, "y": 0, "width": 1280, "height": 460})

    # 5. 手機版
    mobile = browser.new_page(viewport={"width": 414, "height": 896},
                              device_scale_factor=2, is_mobile=True)
    mobile.goto(URL, wait_until="networkidle")
    mobile.evaluate(SAMPLE_JS)
    mobile.wait_for_timeout(300)
    mobile.screenshot(path=str(SHOTS / "site-mobile.png"), full_page=True)

    browser.close()

print("screenshots saved to", SHOTS)
