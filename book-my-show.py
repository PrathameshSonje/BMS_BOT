import asyncio
from playwright.async_api import async_playwright
import requests
import os
from dotenv import load_dotenv

load_dotenv()

print("[DEBUG] Starting script...")
date_id = os.environ.get("DATE_ID")
bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
chat_id = os.environ.get("TELEGRAM_CHAT_ID")
url = f"https://in.bookmyshow.com/movies/bengaluru/demon-slayer-kimetsu-no-yaiba-infinity-castle/buytickets/ET00453147/{date_id}"
print(f"[DEBUG] date_id: {date_id}")
print(f"[DEBUG] url: {url}")

async def check_ticket_status():
    print("[DEBUG] Entered check_ticket_status()")
    async with async_playwright() as p:
        print("[DEBUG] Launched Playwright")
        browser = await p.chromium.launch(headless=False)  # keep headless=False for debugging
        print("[DEBUG] Browser launched")
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) "
                       "Chrome/140.0.0.0 Safari/537.36"
        )
        print("[DEBUG] Context created with custom user agent")
        page = await context.new_page()
        print("[DEBUG] New page created")

        # Load the page and wait
        print(f"[DEBUG] Navigating to {url}")
        await page.goto(url, wait_until="domcontentloaded")
        print("[DEBUG] Page loaded")
        await page.wait_for_timeout(5000)  # wait 5 seconds for JS to render
        print("[DEBUG] Waited 5 seconds for JS to render")

        # Save page snapshot for debugging
        print("[DEBUG] Saving page snapshot to page_snapshot.html...")
        html_content = await page.content()
        with open("page_snapshot.html", "w", encoding="utf-8") as f:
            f.write(html_content)
        print("[DEBUG] Snapshot saved.")

        # Now try to locate the div using XPath and check for 'cbNuwQ' class
        try:
            print(f"[DEBUG] Querying for div with id {date_id}")
            date_div = await page.query_selector(f"xpath=//div[@id='{date_id}']")
            print(f"[DEBUG] date_div: {date_div}")
            if not date_div:
                print("❌ Could not find element with that ID. Check snapshot.html to confirm the structure.")
            else:
                print("[DEBUG] Found date_div, getting class attribute...")
                classes = await date_div.get_attribute("class")
                print(f"[DEBUG] classes: {classes}")
                if classes and "HCNei" in classes:
                    print("✅ Tickets Available")
                    send_telegram_message("✅ Tickets Available", bot_token, chat_id)
                else:
                    print("❌ Not Available Yet")

        except Exception as e:
            print("❌ Error while checking:", e)

        print("[DEBUG] Closing browser...")
        await browser.close()
        print("[DEBUG] Browser closed")

def send_telegram_message(message, bot_token, chat_id):
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    data = {"chat_id": chat_id, "text": message}
    response = requests.post(url, data=data)
    print(f"[DEBUG] Telegram response: {response.text}")

if __name__ == "__main__":
    print("[DEBUG] Running main...")
    asyncio.run(check_ticket_status())
    print("[DEBUG] Script finished.")
