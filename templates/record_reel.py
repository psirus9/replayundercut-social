import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width":1080,"height":1920})
        await pg.goto("file:///home/claude/reel01/reel.html"); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(400)
        el=pg.locator("#v")
        for i in range(int(19.5*30)):
            await pg.evaluate(f"render({i/30})")
            await el.screenshot(path=f"/home/claude/reel01/frames/f{i:04d}.jpg", type="jpeg", quality=92)
        await b.close()
asyncio.run(main())
