"""Chế độ đối tác ?mode=tuvan (10/12/2026 — Bi'S MART gắn link app vào LMS của họ, anh Đức: "họ chỉ check tính năng tư vấn thôi,
còn phần quản trị hay khách hàng là họ không liên quan").

Kiểm (Playwright, chromium + webkit, điện thoại 390px + máy tính 1366px):
  - vào thẳng Tư vấn, không màn nhập mã PG; thanh dưới chỉ Tư vấn / Sản phẩm / Hỏi-Đáp; menu trái chỉ Tài liệu;
  - go() tới quản trị / đơn / khách / hồ sơ bé / trang chủ ... đều về Tư vấn;
  - đi trọn 1 lượt tư vấn người lớn: KHÔNG hỏi đồng ý lưu SĐT, ra được kết quả; màn kết quả + thẻ sản phẩm KHÔNG hiện nút lên đơn /
    giỏ / trình khách / trợ lý AI;
  - gọi THẲNG các đường gửi dữ liệu (phiên tư vấn, trợ lý AI, sendBeacon, XHR, /api cùng tên miền) -> 0 lời gọi tới máy chủ;
  - tải lại trang (mất ?mode=tuvan trên thanh địa chỉ) vẫn giữ chế độ; tab khác cùng máy (PG nội bộ) KHÔNG bị ảnh hưởng.
  KIỂM NGƯỢC trong cùng file: mở app thường -> cùng lời gọi đó PHẢI tới máy chủ (route đếm được), nút quản trị / AI có mặt.
  10/12 chiều: ẩn chốt sale + tồn kho ở chế độ đối tác; nút Quay lại = lùi lịch sử về trang LMS (bỏ back= + danh sách tên miền).
Dùng: python tests/test_che_do_doi_tac.py [thư-mục]   (bản trước 10/12 phải ĐỎ)"""
import sys, os, shutil, tempfile, threading, functools, http.server, socketserver
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = []
def check(n, ok, det=''):
    res.append(bool(ok)); print(('OK   ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(det)[:240]), flush=True)

d = tempfile.mkdtemp()
for it in os.listdir(SRC):
    if it in ('.git', 'api', 'tests', 'node_modules', 'test app', 'docs'): continue
    sp = os.path.join(SRC, it); (shutil.copytree if os.path.isdir(sp) else shutil.copy)(sp, os.path.join(d, it))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=d)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{srv.server_address[1]}/'

# Gọi thẳng mọi đường gửi dữ liệu ra ngoài. Trả về số lời gọi mà TRANG đã thử (không bị chặn ở trang).
PROBE = """async()=>{var out=[];
 try{ await _ntPost('/nutritie-session',{probe:1}); out.push('session'); }catch(e){}
 try{ await fetch(ASST_URL,{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}); out.push('asst'); }catch(e){}
 try{ await fetch('/api/health'); out.push('api-cung-ten-mien'); }catch(e){}
 try{ var x=new XMLHttpRequest(); x.open('POST','https://api.wintop.vn/api/wintop/nutritie-order'); x.send('{}'); out.push('xhr'); }catch(e){}
 try{ if(navigator.sendBeacon('https://api.wintop.vn/api/wintop/nutritie-xp','{}'))out.push('beacon'); }catch(e){}
 await new Promise(function(r){setTimeout(r,400)}); return out;}"""
VIS = """(sel)=>[].filter.call(document.querySelectorAll(sel),function(e){var r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden';}).length"""
BAD = ('[onclick*="cartAdd"],[onclick*="orderFromRec"],[onclick*="presResult"],[onclick*="openPresent"],[onclick*="openAsst"],'
       '[onclick*="go(\'makeorder\')"],[onclick*="go(\'growth\')"],[onclick*="go(\'crm\')"],[onclick*="go(\'admin\')"],[onclick*="go(\'orders\')"],'
       '[onclick*="go(\'home\')"],[onclick*="go(\'promo\')"],[onclick*="go(\'rewards\')"],.fab,#cartb,#notib')

def new_ctx(b, vw):
    ctx = b.new_context(viewport=vw, is_mobile=vw['width'] < 600, has_touch=vw['width'] < 600, service_workers='block')
    hits = []
    def route(r):
        u = r.request.url
        if u.startswith(URL) and '/api/' not in u: return r.continue_()
        if u.startswith('http://lms-thu.test/'):   # trang LMS giả (khác nguồn) có link mở app trong CÙNG TAB
            return r.fulfill(status=200, content_type='text/html; charset=utf-8',
                             body='<!doctype html><title>LMS</title><a id="mo" href="' + URL + '?mode=tuvan">Mo app Nutritie</a>')
        hits.append(u); return r.fulfill(status=200, content_type='application/json', body='{"ok":true}')
    ctx.route('**/*', route)
    return ctx, hits

def boot(pg, url):
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:160]))
    pg.goto(url); pg.wait_for_function("document.getElementById('splash').classList.contains('hide')", timeout=30000); pg.wait_for_timeout(500)
    return errs

with sync_playwright() as p:
    for eng in ('chromium', 'webkit'):
        b = getattr(p, eng).launch()
        for vw in ({'width': 390, 'height': 844}, {'width': 1366, 'height': 800}):
            T = lambda s: f'[{eng} {vw["width"]}] ' + s
            ctx, hits = new_ctx(b, vw); pg = ctx.new_page()
            errs = boot(pg, URL + '?mode=tuvan')
            check(T('cờ chế độ đối tác bật'), pg.evaluate("window.NT_PARTNER===true"))
            check(T('vào thẳng Tư vấn'), pg.evaluate("S.tab") == 'tuvan', pg.evaluate("S.tab"))
            check(T('KHÔNG hiện màn nhập mã PG'), pg.evaluate("getComputedStyle(document.getElementById('login')).display") == 'none')
            tabs = pg.evaluate("[].filter.call(document.querySelectorAll('#nav button'),function(e){return e.offsetWidth>0}).map(function(e){return e.getAttribute('data-t')})")
            check(T('thanh dưới chỉ Tư vấn / Sản phẩm / Hỏi-Đáp'), tabs == ['tuvan', 'sp', 'qa'], tabs)
            dr = pg.evaluate("document.getElementById('drawernav').innerText")
            check(T('menu trái chỉ còn Tài liệu, không quản trị / đơn / khách / xếp hạng / ưu đãi'), 'Tài liệu' in dr and not any(
                k in dr for k in ('Quản trị', 'Lên đơn', 'Đơn của tôi', 'Khách hàng', 'Xếp hạng', 'Ưu đãi', 'Tồn kho', 'Trình khách', 'Đăng xuất', 'Biểu đồ tăng trưởng')), dr[:200])
            moved = pg.evaluate("['admin','makeorder','orders','crm','growth','home','stats','profile','rank','rewards','promo','stock','quiz','feedback','csr'].filter(function(t){go(t);return S.tab!=='tuvan';})")
            check(T('go() tới 15 tab ngoài phạm vi đều về Tư vấn'), moved == [], moved)
            ok_tabs = pg.evaluate("['sp','qa','docs','tuvan'].filter(function(t){go(t);return S.tab===t;})")
            check(T('Sản phẩm / Hỏi-Đáp / Tài liệu / Tư vấn vẫn mở được'), ok_tabs == ['sp', 'qa', 'docs', 'tuvan'], ok_tabs)
            # đi 1 lượt tư vấn người lớn qua NÚT THẬT ở bước 1
            pg.evaluate("go('tuvan');startTV()"); pg.wait_for_timeout(200)
            pg.evaluate("setObj('adult')"); pg.wait_for_timeout(200)
            check(T('bước 1: KHÔNG hiện hộp hỏi đồng ý lưu SĐT'), pg.evaluate(VIS, '.nt-consent') == 0 and 'Đọc cho khách trước khi lưu SĐT' not in pg.evaluate("document.getElementById('view').innerText"))
            step = pg.evaluate("""()=>{S.user.gender='Nam';S.user.age=40;S.user.hist=['Không có'];window.__t=[];var _t=toast;toast=function(m){__t.push(m);_t(m)};next1();toast=_t;return [S.step,__t.slice(-1)[0]||'']}""")
            check(T('bước 1 -> 2 không bị đòi "hỏi khách đồng ý"'), step[0] == 2 and 'đồng ý' not in step[1], step)
            fin = pg.evaluate("""()=>{S.m={w:62,h:168,age:40};S.cls=classify();S.step=4;draw();return S.step}""")
            pg.wait_for_timeout(300)
            v = pg.evaluate("document.getElementById('view').innerText")
            check(T('ra màn kết quả tư vấn'), fin == 4 and len(v) > 200, v[:120])
            check(T('màn kết quả: 0 nút lên đơn / giỏ / trình khách / AI / quản trị đang hiện'), pg.evaluate(VIS, BAD) == 0, pg.evaluate(VIS, BAD))
            check(T('không giữ SĐT / đồng ý khách'), pg.evaluate("S.user.consent===false&&!S.user.phone"))
            pg.evaluate("openP(PRODUCTS[0].id)"); pg.wait_for_timeout(400)
            check(T('thẻ sản phẩm: không nút thêm giỏ / lên đơn'), pg.evaluate(VIS, '[onclick*="cartAdd"],[onclick*="orderFromRec"]') == 0)
            pg.evaluate("closeP()")
            # NĐ 100: SP liên quan trẻ dưới 24 tháng (Baby A+, BioA+) — thẻ SP phải kèm câu "Sữa mẹ là thức ăn tốt nhất..."
            for pid in ('baby', 'bio'):
                pg.evaluate(f"go('sp');openP('{pid}')"); pg.wait_for_timeout(300)
                check(T(f'NĐ100: thẻ {pid} có câu khuyến cáo sữa mẹ'), pg.evaluate("document.getElementById('sheetin').innerText.indexOf(SME_VI)>=0"))
                pg.evaluate("closeP()")
            # nút Back của điện thoại / LMS: mục lịch sử trỏ tab ngoài phạm vi vẫn về Tư vấn
            # TUNG SAI (01/01/2027): closeP() o tren tu lui lich su 1 nhip (ovlSync); chen pushState vao giua nhip do -> webkit doc nham man cu. Cho lui xong roi moi thu.
            pg.wait_for_function("_ovlSelf===0&&!_ovlStack.length&&!(history.state&&history.state.ovl)", timeout=8000); pg.wait_for_timeout(350)
            pg.evaluate("window.__lui=0;addEventListener('popstate',()=>setTimeout(()=>{window.__lui=1},0),{once:true});history.pushState({tab:'admin'},'');history.pushState({tab:'qa'},'')"); pg.go_back()
            pg.wait_for_function('window.__lui===1', timeout=8000)
            check(T('popstate tới mục lịch sử "quản trị" -> về Tư vấn'), pg.evaluate("S.tab") == 'tuvan', pg.evaluate("S.tab"))
            check(T('mở thẳng link (không từ trang khác) -> không có nút Quay lại'), pg.evaluate("!window.NT_BACK&&!document.querySelector('.nt-back')"))
            # 10/12: ẩn tài liệu NỘI BỘ chốt sale (có cả SP dưới 24 tháng) + ô tồn kho tại quầy
            check(T('màn kết quả: không nút "Hướng dẫn chốt sale"'), 'chốt sale' not in pg.evaluate("document.getElementById('view').innerText").lower())
            for pid in pg.evaluate("PRODUCTS.map(function(x){return x.id})"):
                pg.evaluate(f"openP('{pid}')"); pg.wait_for_timeout(150)
                tx = pg.evaluate("document.getElementById('sheetin').innerText").lower()
                check(T(f'thẻ {pid}: không chốt sale / tồn kho'), 'chốt sale' not in tx and 'tồn kho' not in tx, tx[:80])
                pg.evaluate("closeP()")
            pg.evaluate("go('docs')"); pg.wait_for_timeout(200)
            check(T('Tài liệu: không nhóm "Kỹ năng chốt sale"'), 'chốt sale' not in pg.evaluate("document.getElementById('view').innerText").lower())
            pg.evaluate("go('tuvan')")
            del hits[:]
            tried = pg.evaluate(PROBE)
            check(T('gọi thẳng 5 đường gửi dữ liệu -> 0 lời gọi ra máy chủ'), not hits and not tried, (hits, tried))
            pg.reload(); pg.wait_for_function("document.getElementById('splash').classList.contains('hide')", timeout=30000); pg.wait_for_timeout(400)
            pg.evaluate("history.replaceState(null,'',location.pathname)"); pg.reload()
            pg.wait_for_function("document.getElementById('splash').classList.contains('hide')", timeout=30000); pg.wait_for_timeout(400)
            check(T('tải lại không còn ?mode trên địa chỉ -> vẫn chế độ đối tác (cùng tab)'), pg.evaluate("window.NT_PARTNER===true&&S.tab==='tuvan'"))
            check(T('không lỗi JS'), not errs, errs[:2])
            # Nút "Quay lại": mở app từ trang LMS (khác nguồn) TRONG CÙNG TAB -> có nút; bấm = về đúng trang LMS dù đã đi qua nhiều tab
            pgb = ctx.new_page(); pgb.goto('http://lms-thu.test/khoa/3'); pgb.click('#mo')
            pgb.wait_for_function("document.getElementById('splash')&&document.getElementById('splash').classList.contains('hide')", timeout=30000); pgb.wait_for_timeout(300)
            pgb.evaluate("go('sp');go('qa');go('docs');openP(PRODUCTS[0].id)"); pgb.wait_for_timeout(200); pgb.evaluate("closeP();buildDrawer()"); pgb.wait_for_timeout(200)
            bt = pgb.evaluate("(document.querySelector('.nt-back')||{}).innerText||''")
            check(T('mở từ LMS cùng tab -> menu có nút "Quay lại lms-thu.test"'), 'lms-thu.test' in bt, bt)
            pgb.evaluate("setTimeout(ntGoBack,0)"); pgb.wait_for_timeout(1500)
            check(T('bấm Quay lại -> về ĐÚNG trang LMS đã mở app'), pgb.url == 'http://lms-thu.test/khoa/3', pgb.url)
            pgc = ctx.new_page(); boot(pgc, URL + '?mode=tuvan&back=' + 'https%3A%2F%2Fevil.example%2Fx')
            check(T('back= địa chỉ lạ không còn tác dụng (không nút dẫn ra trang lạ)'), pgc.evaluate("!window.NT_BACK&&!document.querySelector('.nt-back')"))
            for x in (pgb, pgc): x.close()
            # KIỂM NGƯỢC: tab khác cùng máy, mở app thường
            pg2 = ctx.new_page(); pg2.add_init_script("localStorage.setItem('nt_pg', JSON.stringify('PG01'));")
            errs2 = boot(pg2, URL)
            check(T('tab PG nội bộ (không ?mode) KHÔNG bị chế độ đối tác'), pg2.evaluate("window.NT_PARTNER===false&&S.tab==='home'"), pg2.evaluate("[window.NT_PARTNER,S.tab]"))
            check(T('kiểm ngược: app thường có nút trợ lý AI + menu Quản trị'), pg2.evaluate(VIS, '.fab') == 1 and 'Quản trị' in pg2.evaluate("document.getElementById('drawernav').innerText"))
            pg2.evaluate("openP('baby')"); pg2.wait_for_timeout(200)
            t2 = pg2.evaluate("document.getElementById('sheetin').innerText").lower()
            check(T('kiểm ngược: app thường VẪN có tồn kho + chốt sale (phép dò biết bắt)'), 'tồn kho' in t2 and 'chốt sale' in t2, t2[:80])
            pg2.evaluate("closeP()")
            del hits[:]
            tried2 = pg2.evaluate(PROBE)
            check(T('kiểm ngược: app thường -> phép dò THẤY lời gọi ra máy chủ (phép dò biết bắt)'), len(hits) >= 3 and 'session' in tried2, (len(hits), tried2))
            check(T('kiểm ngược: không lỗi JS'), not errs2, errs2[:2])
            if eng == 'chromium':
                pg.evaluate("go('tuvan');startTV();setObj('adult')"); pg.wait_for_timeout(300)
                pg.screenshot(path=os.path.join(tempfile.gettempdir(), f'nt_doitac_{vw["width"]}.png'))
            ctx.close()
        b.close()
srv.shutdown()
print(f'TỔNG {sum(res)} / {len(res)}')
sys.exit(0 if all(res) else 1)
