import asyncio
import os
from playwright.async_api import async_playwright
from datetime import datetime

STORAGE_PATH = "auth/google_storage.json"
CALENDAR_URL = "https://calendar.google.com/calendar/u/0/r/day"

async def create_google_calendar_event(title: str, date: str, time: str):
    """
    Create Google Calendar Automatically
    title: "Any utf8"
    date: "2025-02-12"
    time: "14:30" (24h)
    """

    if not os.path.exists(STORAGE_PATH):
        return {"status": "error", "type": "missing_storage_state", "message": "storage_state not found — run login flow first to save auth state"}

    # combine date and time string to datetime — be tolerant of parse errors and return a structured error instead
    try:
        target_dt = datetime.strptime(f"{date} {time}", "%Y-%m-%d %H:%M")
    except ValueError as e:
        return {"status": "error", "type": "parse_error", "message": str(e), "date": date, "time": time}

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(channel="chrome", headless=False)

        context = await browser.new_context(storage_state=STORAGE_PATH)
        page = await context.new_page()

        day_url = f"{CALENDAR_URL}/{target_dt.year}/{target_dt.month}/{target_dt.day}"

        print(0, datetime.now().isoformat())
        # try networkidle first, fallback to domcontentloaded
        # try:
        #     response = await page.goto(day_url, wait_until="networkidle", timeout=2000)
        # except Exception:
        await page.goto(day_url, wait_until="domcontentloaded")

        # detect redirect to login or other unexpected page
        if "accounts.google.com" in page.url or "signin" in page.url:
            await page.screenshot(path="auth_redirect.png")
            await browser.close()
            return {
                    "status": "error",
                    "type": "auth_required",
                    "message": "Redirected to Google login — storage_state may be expired. Run the login flow again.",
                    "url": page.url,
                }

        # make selector wait more robust
        try:
            await page.wait_for_selector("div[role='main']")
        except Exception:
            await page.screenshot(path="page_main_missing.png")
            await browser.close()
            return {
                    "status": "error",
                    "type": "ui_not_found",
                    "message": "Calendar main area not visible.",
                }

        # Click the time slot, tolerant selectors (try both 12h and 24h formats)
        time_label_12 = target_dt.strftime("%-I:%M %p")   # e.g. "10:00 PM"
        time_label_12_alt = target_dt.strftime("%I:%M %p") # zero-padded
        time_label_24 = target_dt.strftime("%H:%M")        # e.g. "22:00"
        print("time_label: ", time_label_12, time_label_12_alt, time_label_24)

        time_locator = page.locator(
            f"div[aria-label*='{time_label_12}'], div[aria-label*='{time_label_12_alt}'], div[aria-label*='{time_label_24}']"
        )

        try:
            await time_locator.first.wait_for(state="visible", timeout=3_000)
            await time_locator.first.click()
        except Exception as e:
            # fallback: open the quick-create modal (press 'c') or click Create button
            print("wait for time_locator first failed: ", e)
        await page.keyboard.press("c")
        print(3, datetime.now().isoformat())
        await page.wait_for_selector("input[aria-label='Title']", timeout=8000)
        print(4, datetime.now().isoformat())
        title_input = page.locator("input[aria-label='Title']")
        await title_input.fill(title)
        save_button = page.locator("button:has-text('Save')")
        await save_button.click()

        await page.wait_for_timeout(1000)
        await browser.close()

        return {"status": "success", "title": title, "date": date, "time": time}

# ---------------------------------------------------------------------
# Local test
# ---------------------------------------------------------------------
if __name__ == "__main__":
    print(asyncio.run(create_google_calendar_event("和领导开会", "2025-11-25", "20:10")))