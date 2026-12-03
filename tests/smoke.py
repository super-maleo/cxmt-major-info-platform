import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__file__))
from lib import *
async def main():
    p,b,pg=await start()
    for n in ACCOUNTS:
        await login(pg,n)
        links=await pg.eval_on_selector_all('.side nav a','els=>els.map(e=>e.getAttribute("href"))')
        for h in links:
            await pg.evaluate(f"location.hash='{h}'");await pg.wait_for_timeout(80)
            t=await pg.inner_text('#view')
            if '权限' in t and '没有' in t: print('NOPERM',n,h)
        # open first record row if any
        await pg.evaluate("location.hash='#home'");await pg.wait_for_timeout(80)
        if await pg.locator('tr.ck').count():
            await pg.locator('tr.ck').first.click();await pg.wait_for_timeout(80)
            for tab in await pg.eval_on_selector_all('[data-rt]','e=>e.map(x=>x.dataset.rt)'):
                await pg.click(f'[data-rt={tab}]');await pg.wait_for_timeout(50)
        print(n,len(links),'pages ok')
    print('ERRS',pg.errs);await b.close()
asyncio.run(main())
