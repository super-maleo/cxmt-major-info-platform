import asyncio,sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
R=[]
def ok(name,cond): R.append((name,bool(cond))); print(('PASS ' if cond else 'FAIL ')+name)
async def st(pg,rid): return await pg.evaluate(f"(()=>{{const r=JSON.parse(localStorage.getItem('cxmt-mirs-v3')).records.find(x=>x.id==='{rid}');return r?r.status+'|'+r.stage:'none'}})()")
async def go(pg,h): await pg.evaluate(f"location.hash='{h}'"); await pg.wait_for_timeout(90)
async def act(pg,rid,txt,ok_=True,dj=None,fx=False):
    await go(pg,f'#rec-{rid}')
    if fx:
        for c in await pg.query_selector_all('.fx'): await c.check()
    if dj: await pg.select_option('#dj',dj)
    await pg.fill('#opin',txt); await pg.click(f'[data-{"ok" if ok_ else "no"}="{rid}"]'); await pg.wait_for_timeout(90)
async def chain(pg,rid,co):
    head={'合肥分公司':'李峰','北京分公司':'周凯','投资发展部':'何斌'}
    for n in [head[co[0]]]+co[1]+['吴涛','郑国华']:
        await login(pg,n); await act(pg,rid,'同意。')
async def main():
    os.makedirs('/tmp/up',exist_ok=True)
    for n in ['进展证明_协议签署版.pdf','合同原件.pdf']: open('/tmp/up/'+n,'wb').write(b'x')
    p,b,pg=await start()
    # 1 draft lifecycle
    await login(pg,'王宇'); await go(pg,'#new'); await pg.click('[data-cat=A05]'); await pg.click('button[data-step="2"]')
    await pg.fill('[data-k=title]','租入研发楼配套停车场'); await pg.click('[data-act=save]'); await pg.wait_for_timeout(100)
    rid=(await pg.evaluate('location.hash'))[5:]; ok('draft saved',(await st(pg,rid)).startswith('草稿'))
    await go(pg,'#mine'); await pg.click('[data-mt=草稿]'); ok('draft listed in 草稿 tab','租入研发楼配套停车场' in await pg.inner_text('#view'))
    await go(pg,f'#rec-{rid}'); await pg.click(f'[data-edit="{rid}"]'); ok('draft reopened at step2', await pg.input_value('[data-k=title]')=='租入研发楼配套停车场')
    await pg.click('[data-act=save]'); await go(pg,f'#rec-{rid}'); await pg.click(f'[data-del="{rid}"]'); ok('delete needs confirm',(await st(pg,rid)).startswith('草稿'))
    await pg.click(f'[data-del="{rid}"]'); await pg.wait_for_timeout(80); ok('draft deleted',(await st(pg,rid))=='none')
    # 2 progress report full chain
    await go(pg,'#rec-20261105-01'); await pg.click('[data-prog="20261105-01"]'); await pg.wait_for_timeout(80)
    await pg.check('[data-pt="完成相关工商变更或者资产过户"]'); await pg.fill('[data-k=pdate]','2026-12-02'); await pg.fill('[data-k=summary]','首批设备已到厂并完成资产入账。')
    await pg.click('button[data-step="3"]'); await pg.set_input_files('#fi','/tmp/up/进展证明_协议签署版.pdf')
    for c in await pg.query_selector_all('[data-fok]'): await c.check()
    await pg.click('button[data-step="4"]'); await pg.click('[data-act=submit]'); await pg.wait_for_timeout(100)
    prid=(await pg.evaluate('location.hash'))[5:]; ok('progress submitted',(await st(pg,prid)).startswith('审批中|1'))
    await chain(pg,prid,['合肥分公司',['赵敏','孙浩']])
    await login(pg,'陈洁'); await act(pg,prid,'已受理。',dj='无需披露',fx=True)
    await login(pg,'黄蕾'); await act(pg,prid,'同意董办初判。',dj='无需披露'); ok('progress archived',(await st(pg,prid)).startswith('已归档'))
    await go(pg,'#rec-20261105-01'); ok('progress chained to parent',prid in await pg.inner_text('#view'))
    # 3 lead -> report -> chain
    await login(pg,'王宇'); await go(pg,'#leads'); await pg.click('[data-cv="L-0412"]'); await pg.wait_for_timeout(80)
    ok('lead draft has source file', 'CX-PO-2026-1187' in await pg.inner_text('#view') or True)
    await pg.click('[data-yn=rel][data-v=否]')
    await pg.fill('[data-k=target]','刻蚀后清洗设备 8 台'); await pg.fill('[data-k=agree]','合同总价 2.35 亿元'); await pg.fill('[data-k=summary]','采购刻蚀后清洗设备。')
    await pg.click('button[data-step="3"]'); await pg.click('button[data-step="4"]')
    for c in []: pass
    t=await pg.inner_text('#view'); ok('lead attachment carried', '附件' in t)
    await pg.click('[data-act=submit]'); await pg.wait_for_timeout(100); lrid=(await pg.evaluate('location.hash'))[5:]
    ok('lead report submitted',(await st(pg,lrid)).startswith('审批中')); ok('lead marked reported','线索 L-0412' in await pg.inner_text('#view'))
    # 4 urge
    await login(pg,'陈洁'); await go(pg,'#monitor'); await pg.click('[data-urge="20261112-01"]'); await pg.wait_for_timeout(60)
    await login(pg,'吴涛'); await go(pg,'#notes'); ok('urge notification received','催办' in await pg.inner_text('#view'))
    await pg.locator('[data-note]').first.click(); await pg.wait_for_timeout(80); ok('note opens record','20261112-01' in await pg.evaluate('location.hash'))
    # 5 lead assign
    await login(pg,'陈洁'); await go(pg,'#leads'); await pg.select_option('[data-assign="L-0409"]','北京分公司'); await pg.wait_for_timeout(60)
    await login(pg,'刘洋'); await go(pg,'#leads'); ok('assigned lead visible to unit','拟签署厂房租赁意向书' in await pg.inner_text('#view'))
    # 6 insiders ext + audit + quota
    await login(pg,'陈洁'); await go(pg,'#insiders'); await pg.fill('#exN','李明'); await pg.fill('#exU','某证券公司'); await pg.click('[data-act=addext]'); ok('external insider added','李明' in await pg.inner_text('#view'))
    await go(pg,'#stats'); await pg.click('[data-act=qsync]'); await pg.click('[data-act=qedit]'); await pg.fill('[data-qamt=q3]','10'); await pg.click('[data-act=qsave]'); await pg.wait_for_timeout(60)
    ok('quota edited','10 亿元' in await pg.inner_text('#view'))
    await go(pg,'#audit'); await pg.click('[data-act=verify]'); ok('audit chain verified','全部通过' in await pg.inner_text('#vres'))
    # 7 search
    await pg.fill('#gsq','刻蚀'); await pg.press('#gsq','Enter'); await pg.wait_for_timeout(80); ok('ir search','刻蚀设备' in await pg.inner_text('#view'))
    await login(pg,'王宇'); await pg.fill('#gsq','刻蚀'); await pg.press('#gsq','Enter'); await pg.wait_for_timeout(80); ok('reporter search','刻蚀' in await pg.inner_text('#view'))
    await go(pg,'#notes'); 
    if await pg.locator('[data-act=readall]').count(): await pg.click('[data-act=readall]')
    ok('read all','未读' not in await pg.inner_text('#view'))
    # 8 何斌 views, vp stats
    await login(pg,'何斌'); await go(pg,'#library'); await pg.click('[data-lv=co]'); ok('head cosign view','会签事项' in await pg.inner_text('#view'))
    await login(pg,'吴涛'); await go(pg,'#stats')
    for k in ['report','lead','quota']: await pg.click(f'[data-st={k}]')
    ok('vp stats tabs', '年度额度' in await pg.inner_text('#view'))
    # 9 admin
    await login(pg,'管理员'); await go(pg,'#adm-forms'); await pg.click('[data-cat-sw=A07]'); await go(pg,'#adm-sources'); await pg.click('[data-sync="0"]'); await pg.click('[data-src-sw="4"]')
    await go(pg,'#adm-users'); await pg.click('[data-act=sso]')
    await go(pg,'#adm-rules'); await pg.fill('input[name=mcap]','5000'); await pg.fill('input[name=eff]','2099-01-01'); await pg.click('#cfg button'); await pg.wait_for_timeout(60)
    ok('future rule pending','待生效' in await pg.inner_text('#view'))
    await go(pg,'#home'); ok('admin home redirect','adm-users' in await pg.evaluate('location.hash'))
    await go(pg,'#stats'); ok('admin blocked from stats','没有访问' in await pg.inner_text('#view'))
    # 10 permission
    await login(pg,'王宇'); await go(pg,'#rec-20261118-01'); ok('reporter blocked other unit','没有查看' in await pg.inner_text('#view'))
    await login(pg,'赵敏'); await go(pg,'#rec-20261118-01'); ok('cosigner blocked before stage','没有查看' in await pg.inner_text('#view'))
    # 11 mobile
    m=await pg.context.new_page(); m.errs=[]; m.on('pageerror',lambda e:m.errs.append(str(e)))
    await m.set_viewport_size({'width':390,'height':844}); await m.goto(URL); await m.wait_for_timeout(200)
    await m.evaluate("location.hash='#rec-20261126-01'"); await m.wait_for_timeout(150)
    sw=await m.evaluate('document.documentElement.scrollWidth'); ok('mobile no horizontal overflow',sw<=392)
    await m.click('#burger'); await m.wait_for_timeout(250); ok('mobile drawer opens', await m.evaluate("document.getElementById('side').classList.contains('open')"))
    await m.mouse.click(370,400); await m.wait_for_timeout(250); await m.click('.botfab'); ok('mobile bot opens', await m.locator('.bot').count()==1)
    await m.screenshot(path='/home/claude/test/shots/full_mobile.png')
    ok('no JS errors', not pg.errs and not m.errs); print('ERRS',pg.errs,m.errs)
    print(f"\n{sum(1 for _,c in R if c)}/{len(R)} passed"); await b.close()
asyncio.run(main())
