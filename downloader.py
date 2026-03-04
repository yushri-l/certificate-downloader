import asyncio
import os
from playwright.async_api import async_playwright


async def download_certificate(url, output_folder="downloads"):

    os.makedirs(output_folder, exist_ok=True)

    print(f"\nProcessing: {url}")

    try:
        async with async_playwright() as p:

            browser = await p.chromium.launch(headless=True)

            context = await browser.new_context(accept_downloads=True)

            page = await context.new_page()

            # Try loading page
            try:
                await page.goto(url, timeout=20000)
            except Exception as e:
                print("Page failed to load")
                print(e)
                await browser.close()
                return

            # Try finding the button
            try:
                button = await page.wait_for_selector("text=Print Certificate", timeout=10000)
            except:
                print("'Print Certificate' button not found")
                await browser.close()
                return

            # Try downloading
            try:
                async with page.expect_download() as download_info:
                    await button.click()

                download = await download_info.value

                filename = download.suggested_filename

                path = os.path.join(output_folder, filename)

                await download.save_as(path)

                print(f"Downloaded: {path}")

            except Exception as e:
                print("Download failed")
                print(e)

            await browser.close()

    except Exception as e:
        print("Unexpected error occurred")
        print(e)