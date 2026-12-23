# -*- coding: utf-8 -*-
"""Phép thử Nutritie — ĐỒNG BỘ VỚI NHỮNG MỤC ĐÃ CHỐT TRÊN WEB (23/12/2026):
  L1 liên hệ Maison Health: một số 0866 903 788, địa chỉ + email mới; chế độ đối tác (?mode=tuvan) không hiện; không còn số 024
  N1 chứng nhận nhà máy Aiwado là bản còn hạn (đến 14/08/2028), không còn 2 tờ hết hạn 14/08/2025
  V1 Kho đổi quà + Vòng quay tạm ẩn ở mọi lối vào, không tự sinh mã voucher, không khoe Xu; Xu cũ vẫn giữ
  D1 màn dài trên máy WebKit (iPhone) không có ô đen góc trái · H1 thanh trên không gãy chữ khi có giỏ hàng
    python tests/test_dong_bo_web_2312.py            -> phải ĐẠT
    MUT=<kiểu> python tests/test_dong_bo_web_2312.py -> phải SAI (MUTS)"""
import functools, http.server, io, os, re, shutil, socketserver, sys, tempfile, threading
from PIL import Image
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MUT = os.environ.get("MUT", ""); res = []


def check(n, ok, det=""):
    res.append(bool(ok)); print(("OK   " if ok else "FAIL ") + n + ("" if ok else "  " + str(det)[:300]))


d = tempfile.mkdtemp()
for it in os.listdir(SRC):
    if it in (".git", "tests", "node_modules", "test app", "docs"): continue
    sp = os.path.join(SRC, it); (shutil.copytree if os.path.isdir(sp) else shutil.copy)(sp, os.path.join(d, it))
idx = os.path.join(d, "index.html"); h = open(idx, encoding="utf-8").read()
MUTS = {
    "bat_qua": ("var RW_ON=false;", "var RW_ON=true;"),
    "so_024": ('hot:"0866 903 788",tel:"0866903788"', 'hot:"0247 300 0000",tel:"02473000000"'),
    "iso_cu": ('"assets/dr/aiwado_iso22000_2028.jpg"', '"assets/dr/khong_co.jpg"'),
    "o_den": ("fadeUp .28s var(--ease) backwards", "fadeUp .28s var(--ease) both"),
    "gay_chu": ('.hdr:has(#cartb[style*="display: flex"]) .hdr-tt{display:none}', ".khong{}"),
}
if MUT:
    if MUT not in MUTS: sys.exit("[DUNG] MUT lạ: " + MUT)
    a, b_ = MUTS[MUT]
    if a not in h: sys.exit("[DUNG] không cài được kiểu lỗi " + MUT)
    h = h.replace(a, b_)
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); URL = f"http://127.0.0.1:{srv.server_address[1]}/"


def router(r):
    if r.request.url.startswith(URL): return r.continue_()
    if "api.wintop.vn" in r.request.url: return r.fulfill(status=200, content_type="application/json", headers={"access-control-allow-origin": "*", "access-control-allow-headers": "*"}, body="{}")
    return r.abort()


def fresh(ctx, errs, q=""):
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.route("**/*", router); pg.goto(URL)
    pg.evaluate("()=>{localStorage.clear();localStorage.setItem('nt_pg',JSON.stringify('PG01'));localStorage.setItem('nt_xu','500')}")
    pg.goto(URL + q); pg.wait_for_timeout(2600); pg.evaluate("()=>{['splash','login'].forEach(i=>{var s=document.getElementById(i);if(s)s.style.display='none'})}")
    return pg


VIS = "s=>[...document.querySelectorAll(s)].filter(e=>e.offsetParent!==null&&e.getBoundingClientRect().width>0).length"
V = "document.getElementById('view').innerText"
with sync_playwright() as p:
    for eng in ("chromium", "webkit"):
        T = lambda s: f"[{eng}] {s}"; errs = []; b = getattr(p, eng).launch()
        ctx = b.new_context(viewport={"width": 390, "height": 844}, service_workers="block"); pg = fresh(ctx, errs)
        # ---- V1
        for t in ("home", "profile", "promo", "tuvan", "sp"):
            pg.evaluate("t=>go(t)", t); pg.wait_for_timeout(250); x = pg.evaluate(V)
            check(T(f"V1 màn {t}: không còn lối vào đổi quà / vòng quay / Xu"), pg.evaluate(VIS, "[onclick*=\"go('rewards')\"],[onclick*=openWheel],.rwx,.rw-balcard,.rw-pill") == 0 and not re.search(r"đổi quà|Vòng quay|voucher|\bXu\b", x, re.I), x[:200])
        pg.evaluate("go('rewards')"); pg.wait_for_timeout(200); check(T("V1 gọi thẳng màn đổi quà -> về Trang chủ"), pg.evaluate("S.tab") == "home", pg.evaluate("S.tab"))
        pg.evaluate("()=>{try{openWheel()}catch(e){}}"); check(T("V1 vòng quay không mở"), pg.evaluate(VIS, "#wheel.open") == 0)
        r = pg.evaluate("()=>{var n=dynNotifs().length;xuAdd(10,'thử');return [xuBal(),dynNotifs().length-n,document.body.innerText.indexOf('+10 Xu')>=0]}")
        check(T("V1 Xu cũ còn giữ, cộng ngầm, không báo"), r[0] == 510 and r[1] == 0 and not r[2], r)
        nt = pg.evaluate("dynNotifs().map(n=>n.t+' '+n.d).join('|')"); check(T("V1 chuông không mời quay / đổi quà"), not re.search(r"quay may mắn|đổi quà", nt, re.I), nt)
        # ---- L1
        pg.evaluate("go('profile')"); pg.wait_for_timeout(300); x = pg.evaluate("(document.querySelector('[data-lh]')||{}).innerText||''"); a = pg.evaluate("(document.querySelector('[data-lh] a')||document.body).getAttribute('href')")
        check(T("L1 Hồ sơ: gọi 0866 903 788, địa chỉ Hồng Mai, email Maison Health"), a == "tel:0866903788" and all(k in x for k in ("0866 903 788", "38, ngõ 156 Hồng Mai", "marketing@maisonhealth.vn", "Maison Health")), (a, x))
        # ---- N1
        pg.evaluate("go('docs')"); pg.wait_for_timeout(300); x = pg.evaluate(V); check(T("N1 Tài liệu: Aiwado ISO 22000 hiệu lực đến 14/08/2028"), "hiệu lực đến 14/08/2028" in x, x[-300:])
        ok = pg.evaluate("async()=>{const o=[];for(const f of CERT_BOT){const i=new Image();i.src=rimg(f);await new Promise(r=>{i.onload=i.onerror=r});o.push([fileReady(f),i.naturalWidth])}return o}")
        check(T("N1 chứng nhận mở được ảnh"), ok and all(k[0] and k[1] > 800 for k in ok), ok)
        # ---- H1
        pg.evaluate("()=>{S.cart={pedia:1,mama:2};go('makeorder')}"); pg.wait_for_timeout(300)
        g = pg.evaluate("()=>{var e=document.querySelector('.hdr-tt b'),r=e.getBoundingClientRect();return [r.width,r.height,document.querySelector('.hdr').scrollWidth<=innerWidth&&document.getElementById('cartb').offsetWidth>0]}")
        check(T("H1 có giỏ hàng: chữ thanh trên không gãy 2 dòng"), g[2] and g[1] < 26, g)
        # ---- D1
        for t in ("home", "sp"):
            pg.evaluate("t=>{closeP&&closeP();go(t);scrollTo(0,0)}", t); pg.wait_for_timeout(700)
            im = Image.open(io.BytesIO(pg.screenshot())).convert("L").crop((0, 57, 12, 115)); k = sum(1 for v in im.tobytes() if v < 30)
            check(T(f"D1 màn {t}: không có ô đen góc trái"), k < 20, k)
        # ---- doi tac
        q = fresh(ctx, errs, "?mode=tuvan"); check(T("L1 chế độ đối tác: không hiện khối liên hệ công ty"), q.evaluate(VIS, "[data-lh]") == 0); q.close()
        check(T("Không lỗi JavaScript"), not errs, errs[:3]); b.close()
src = re.sub(r"/\*.*?\*/", "", h, flags=re.S); src = re.sub(r"base64,[A-Za-z0-9+/=]+", "", src)
check("L1 không còn số 024 / 0247 trong app", not re.search(r"\b024[37]?[ .]\d{3}|\b024\d{7,8}\b", src))
check("N1 không còn nhắc 2 tờ chứng nhận hết hạn", "cn_aiwado" not in src and "HACCP, FSSC" not in src)
print(f"\nTỔNG {sum(res)} / {len(res)}")
sys.exit(0 if all(res) else 1)
