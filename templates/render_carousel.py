import sys, asyncio
from playwright.async_api import async_playwright
async def main(html, n, out):
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width":1080,"height":1350})
        await pg.goto("file://"+html); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(500)
        for i in range(1,n+1):
            await pg.locator(f"#s{i}").screenshot(path=f"{out}/slide{i}.png")
        await b.close()
asyncio.run(main(sys.argv[1], int(sys.argv[2]), sys.argv[3]))
