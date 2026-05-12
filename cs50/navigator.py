import asyncio
from playwright.async_api import async_playwright

async def get_browser_state(url):
    # 1. Start Playwright
    async with async_playwright() as p:
        # 2. Launch Browser (headless=False lets you see it happen)
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        # 3. Go to the URL
        print(f"Navigating to {url}...")
        await page.goto(url)

        # 4. Wait for the page to load fully
        await page.wait_for_load_state("networkidle")

        # 5. Extract "Actionable" elements
        # We only care about things the agent can click or type in
        elements = await page.query_selector_all("button, a, input, [role='button']")
        
        print("\n--- Interactive Elements Found ---")
        for i, el in enumerate(elements[:15]): # Limit to first 15 for now
            text = await el.inner_text()
            tag = await el.evaluate("el => el.tagName")
            if text.strip() or tag == "INPUT":
                print(f"ID {i}: [{tag}] {text.strip()}")

        # 6. Take a screenshot (The AI's 'Eyes')
        await page.screenshot(path="view.png")
        print("\nScreenshot saved as view.png")

        await browser.close()

# Run the script
if __name__ == "__main__":
    target_url = "https://www.google.com"
    asyncio.run(get_browser_state(target_url))