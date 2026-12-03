import asyncio,sys;sys.path.insert(0,__import__('os').path.dirname(__file__))
from lib import *
async def main():
    p,b,pg=await start(1500,950)
    await login(pg,'陈洁'); await pg.wait_for_timeout(200); await shot(pg,'v4_home',False)
    await pg.evaluate("location.hash='#stats'"); await pg.wait_for_timeout(200); await shot(pg,'v4_quota')
    await pg.click('[data-st=lead]'); await shot(pg,'v4_lead')
    await pg.click('[data-st=report]'); await shot(pg,'v4_report',False)
    await pg.click('[data-st=quota]'); await pg.click('[data-act=qedit]'); await pg.fill('[data-qamt=q5]','250'); await pg.click('[data-act=qsave]'); await pg.wait_for_timeout(100)
    print('q5 status after edit:', (await pg.inner_text('#view')).count('超额'))
    await pg.evaluate("location.hash='#rec-20261121-01'"); await pg.wait_for_timeout(150)
    await pg.click('.botfab'); 
    for q in ['这个事项需要披露吗？','募集资金使用进度？','本年自动采集了多少线索？']:
        await pg.click(f'.bot [data-q="{q}"]') if await pg.locator(f'.bot [data-q="{q}"]').count() else (await pg.fill('#bq',q), await pg.press('#bq','Enter'))
        await pg.wait_for_timeout(120)
    await shot(pg,'v4_bot',False)
    print((await pg.inner_text('#chat'))[-700:])
    await login(pg,'王宇'); await pg.click('.botfab'); await pg.fill('#bq','担保额度还剩多少'); await pg.press('#bq','Enter'); await pg.wait_for_timeout(100)
    print('reporter:',(await pg.inner_text('#chat'))[-80:])
    print('ERRS',pg.errs); await b.close()
asyncio.run(main())
