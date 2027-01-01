# -*- coding: utf-8 -*-
"""Tấm chi tiết sản phẩm (01/01/2027): ảnh bay từ thẻ, đóng về đúng chỗ, 3 ô cách pha đọc từ hồ sơ (thiếu thì không hiện), một việc chính "Tư vấn khách", dải tên khi cuộn, chế độ đối tác không có nút giỏ / đơn.
Kiểm ngược: MUT=ten_lap|bia_so|nut_troi|sot_dau|vet_dung phải SAI."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MUT = os.environ.get('MUT', '')
HTML = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
DOI = {'ten_lap': ('\'<div class="pb pd-tam">\'+pdtHead', '\'<div class="pb pd-tam">\'+pdtHead+pdtHead'), 'bia_so': ("if(!m||!n||!k)return '';", 'm=m||[0,4];n=n||[0,1];'), 'nut_troi': ('.pd-dong{position:sticky', '.pd-dong{position:relative'), 'sot_dau': ("if(gan)gan.style.viewTransitionName=''; H", "var d=den(); if(d)d.style.viewTransitionName=''; H"), 'vet_dung': ('navVet();if(t', 'if(t')}
if MUT:
    a, b = DOI[MUT]; assert a in HTML, MUT; HTML = HTML.replace(a, b)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
sv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); threading.Thread(target=sv.serve_forever, daemon=True).start()
GOC = f'http://127.0.0.1:{sv.server_port}/'; KQ = []
def D(n, ok, x=''):
    KQ.append(bool(ok)); print('OK  ' if ok else 'FAIL', f'[{B} {MD}]', n, '' if ok else str(x)[:250])
def chan(r):
    u = r.request.url
    if not u.startswith(GOC): r.abort()
    elif r.request.resource_type == 'document': r.fulfill(body=HTML, content_type='text/html; charset=utf-8')
    else: r.continue_()
# moc cuon lay DUNG LUC cham (trinh duyet thu tu cuon cho the lot vao man roi moi bam); cho theo dieu kien toi 6 giay, khong cho co dinh (may GitHub cham)
def MOC(g): g.evaluate("addEventListener('click',()=>{window.__y=scrollY},{capture:true,once:true})")
def CHO(g, y):
    try: g.wait_for_function("y=>!document.getElementById('sheet').classList.contains('open')&&Math.abs(scrollY-y)<3", arg=y, timeout=6000)
    except Exception: pass
def mo(p, B):
    kw = dict(p.devices['iPhone 14']); kw.pop('default_browser_type', None); kw['viewport'] = {'width': 390, 'height': 750}
    b = getattr(p, B).launch(); c = b.new_context(**kw, service_workers='block'); g = c.new_page(); g.set_default_timeout(8000); c.route('**/*', chan); return b, g
for B, MD in (('chromium', 'doitac'), ('webkit', 'doitac'), ('chromium', 'pg')):
    with sync_playwright() as p:
        b, g = mo(p, B); L = []; g.on('pageerror', lambda e: L.append(str(e)[:150]))
        if MD == 'pg': g.add_init_script("try{localStorage.setItem('nt_pg',JSON.stringify('PG01'))}catch(e){}")
        g.goto(GOC+('?mode=tuvan' if MD=='doitac' else ''),wait_until='domcontentloaded'); g.wait_for_timeout(3600)
        if MD=='pg': g.evaluate("(()=>{const l=document.getElementById('login');if(l)l.style.display='none';if(!S.pg){S.pg='PG01'};document.body.style.overflow=''})()")
        tx=lambda:g.evaluate("document.getElementById('nav').style.getPropertyValue('--tx')"); x0=tx()
        g.locator('#nav button[data-t=sp]').click(); g.wait_for_timeout(700); D('vet chon truot theo tab',tx()!=x0 and tx()!='',[x0,tx()])
        g.evaluate("window.scrollTo(0,620)"); g.wait_for_timeout(300); MOC(g); g.locator('.spx-card').nth(0).click(); y=g.evaluate('__y'); g.wait_for_timeout(130); g.wait_for_timeout(800)
        D('mo dung tam',g.evaluate("document.getElementById('sheet').classList.contains('open')&&/Canxi Pro/.test(document.querySelector('.pdt-head').innerText)")); D('ten chi 1 lan o dau tam',g.evaluate("(document.querySelector('.pd-tam').innerText.slice(0,160).match(/Nutritie Canxi Pro A\\+/g)||[]).length")==1)
        D('3 o so lieu',g.locator('.pd-ba>div').count()==3); D('khong tran ngang',g.evaluate("(()=>{const s=document.querySelector('.sheet-panel');return s.scrollWidth<=s.clientWidth&&document.documentElement.scrollWidth<=innerWidth})()"))
        g.evaluate("document.querySelector('.sheet-panel').scrollTo(0,1400)"); g.wait_for_timeout(300)
        D('nut dong + nut chinh van trong tam nhin khi cuon',g.evaluate("(()=>{const f=s=>{const r=document.querySelector(s).getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight};return f('.pd-dong .x')&&f('.pactbar .btnP')})()"))
        g.evaluate("document.querySelector('.sheet-panel').scrollTo(0,1e6)"); g.wait_for_timeout(300)
        g.locator('.pd-dong .x').click(); CHO(g,y); g.wait_for_timeout(600); D('dong: dung cho cu',not g.evaluate("document.getElementById('sheet').classList.contains('open')") and abs(g.evaluate('scrollY')-y)<3,[y,g.evaluate('scrollY')])
        g.locator('.spx-card').nth(1).click(); g.wait_for_timeout(900); g.go_back(); g.wait_for_timeout(700); D('Back cua may chi dong tam',not g.evaluate("document.getElementById('sheet').classList.contains('open')") and g.evaluate('S.tab')=='sp',g.evaluate('S.tab'))
        g.evaluate("go('sp')"); g.locator('.spx-card').nth(0).click(); g.wait_for_timeout(700); g.locator('.pd-dong .x').click(); g.wait_for_function("!document.getElementById('sheet').classList.contains('open')"); g.evaluate("document.querySelectorAll('.spx-card')[1].click()"); g.wait_for_timeout(1300); D('cham nhanh: mo dung san pham ke',g.evaluate("document.querySelectorAll('.spx-card')[1].innerText.includes(document.querySelector('.pd-dong b').textContent)")); g.locator('.pd-dong .x').click(); g.wait_for_timeout(1300)
        D('khong con ten hieu ung sot',g.evaluate("![...document.querySelectorAll('*')].some(e=>e.style.viewTransitionName)"))
        g.evaluate("moP('glupro',null)"); g.wait_for_timeout(500); D('Glupro thieu cach pha: khong 3 o, co nhan kcal',g.locator('.pd-ba').count()==0 and g.locator('.phero .kc').count()==1)
        g.locator('.pactbar .btnP').click(); g.wait_for_timeout(800); D('Tu van khach mo buoc 1',g.evaluate("S.tab+S.step+document.getElementById('sheet').classList.contains('open')")=='tuvan1false',g.evaluate("[S.tab,S.step]"))
        if MD=='doitac': g.evaluate("go('sp');openP('mama')"); g.wait_for_timeout(300); D('doi tac: khong nut gio / don',g.evaluate("![...document.querySelectorAll('#sheetin button')].some(b=>b.offsetParent&&/giỏ|đơn/i.test(b.innerText))"))
        D('khong loi ma',not L,L)
        b.close()
print(f'TỔNG {sum(KQ)} / {len(KQ)}'); sys.exit(0 if all(KQ) else 1)
