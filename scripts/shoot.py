"""Playwright로 메인/동작/교체 화면 스크린샷을 자동 캡처한다.

Streamlit은 내부 스크롤 컨테이너를 쓰기 때문에 full_page가 잘 안 먹는다.
대신 충분히 큰 viewport를 사용해 한 화면에 담아 캡처한다.
"""
import os
import time
from playwright.sync_api import sync_playwright

URL = os.environ.get("APP_URL", "http://localhost:8767")
OUT = os.path.join(os.path.dirname(__file__), "..", "screenshots")
os.makedirs(OUT, exist_ok=True)


def click_button(page, name):
    btn = page.get_by_role("button", name=name, exact=False).first
    btn.scroll_into_view_if_needed()
    btn.click()


with sync_playwright() as p:
    browser = p.chromium.launch()

    # --- 메인 화면 (보통 높이) ---
    page = browser.new_page(viewport={"width": 1440, "height": 1000},
                            device_scale_factor=2)
    page.goto(URL, wait_until="networkidle")
    time.sleep(4)
    page.screenshot(path=os.path.join(OUT, "01_main.png"))
    print("saved 01_main.png")
    page.close()

    # --- 동작 화면 + 교체 (큰 높이로 전체 캡처) ---
    page = browser.new_page(viewport={"width": 1600, "height": 3400},
                            device_scale_factor=2)
    page.goto(URL, wait_until="networkidle")
    time.sleep(4)

    click_button(page, "사내 워크숍 기획 예시 불러오기")
    time.sleep(2)
    click_button(page, "Task Chain 생성하기")
    time.sleep(5)
    page.screenshot(path=os.path.join(OUT, "02_chain.png"), full_page=True)
    print("saved 02_chain.png")

    try:
        click_button(page, "Node 교체 예시 실행")
        time.sleep(4)
        page.screenshot(path=os.path.join(OUT, "03_swap.png"), full_page=True)
        print("saved 03_swap.png")
    except Exception as e:
        print("swap shot skipped:", e)

    browser.close()
print("DONE")
