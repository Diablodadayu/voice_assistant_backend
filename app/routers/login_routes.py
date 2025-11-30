import asyncio
import os
from fastapi import APIRouter
from playwright.async_api import async_playwright

router = APIRouter()

STORAGE_PATH = "auth/google_storage.json"
USER_DATA_DIR = "auth/user_data"

@router.post("/login")
async def login():
    """
    First time run: Playwright open browser window
    User manually login, and then save auth info.
    """
    # storage_state exist, return
    if os.path.exists(STORAGE_PATH):
        return {
            "logged": 1,
            "message": "Already logged in. Storage state exists."}

    # make dirs recursively
    os.makedirs("auth", exist_ok=True)

    asyncio.create_task(open_login_browser())

    return {
        "logged": 0,
        "message": "Browser opened. Please login manually. After successful login, window will close automatically."
    }


async def open_login_browser():
    """
    open browser in agent mode。
    save storage_state, then close。
    """
    async with async_playwright() as pw:
        browser_context = await pw.chromium.launch_persistent_context(
            USER_DATA_DIR,
            channel="chrome",   # use Chrome instead of Chromium
            headless=False,   # open real browser window
            args=[
                "--start-maximized",
                "--no-default-browser-check",
                "--no-first-run",
                "--disable-blink-features=AutomationControlled",
                "--disable-infobars",
            ],
            ignore_default_args=["--enable-automation"],  # remove explicit automation flag
        )

        page = await browser_context.new_page()

        await page.goto("https://accounts.google.com/")

        print("Waiting for user to complete login...")

        # wait login finishing（ Google redirect）
        try:
            await page.wait_for_function(
                """() => document.body.innerText.includes("Google123")""",
                timeout=0  # no timeout
            )
        except Exception as e:
            print("wait for login failed: ", e)
            pass

        # save login state
        await browser_context.storage_state(path=STORAGE_PATH)

        print("Login completed. Storage saved at:", STORAGE_PATH)

        await browser_context.close()