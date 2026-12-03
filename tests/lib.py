"""Helper for driving the CXMT prototype. Usage: from lib import *"""
import asyncio, os
from playwright.async_api import async_playwright
import pathlib
URL=(pathlib.Path(__file__).resolve().parent.parent/'index.html').as_uri()
UIDS={'王宇':'u01','刘洋':'u02','张琳':'u03','李峰':'u04','周凯':'u05','何斌':'u06','赵敏':'u07','孙浩':'u08','吴涛':'u09','郑国华':'u10','陈洁':'u11','黄蕾':'u12','管理员':'u13'}
ACCOUNTS={'王宇':'CX10231','刘洋':'CX20418','张琳':'CX00872','李峰':'CX10005','周凯':'CX20003','何斌':'CX00310','赵敏':'CX00221','孙浩':'CX00256','吴涛':'CX00012','郑国华':'CX00002','陈洁':'CX00533','黄蕾':'CX00019','管理员':'admin'}
async def start(w=1400,h=900):
    p=await async_playwright().start()
    b=await p.chromium.launch(executable_path=os.environ.get('CHROME') or None,args=['--no-sandbox'])
    ctx=await b.new_context(viewport={'width':w,'height':h})
    pg=await ctx.new_page(); pg.errs=[]
    pg.on('pageerror',lambda e:pg.errs.append(str(e)))
    await pg.goto(URL); await pg.wait_for_timeout(300)
    return p,b,pg
async def login(pg,name):
    """log out if needed and log in by 工号+密码"""
    if await pg.locator('#av').count():
        await pg.click('#av'); await pg.click('[data-act=logout]')
    await pg.click(f'[data-enter={UIDS[name]}]')
    await pg.wait_for_timeout(150)
async def text(pg): return await pg.inner_text('#root')
async def shot(pg,name,full=True): await pg.screenshot(path=f'/home/claude/test/shots/{name}.png',full_page=full)
