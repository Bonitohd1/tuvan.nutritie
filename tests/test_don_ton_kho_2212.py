# -*- coding: utf-8 -*-
"""Phép thử Nutritie — ĐƠN HÀNG, TỒN KHO, BỔ SUNG HÀNG, SỐ LIỆU THẬT (22/12/2026, sổ QA NT-04 / 05 / 06 / 07 + rà trước nghiệm thu).
Bấm nút thật, máy chủ GIẢ ghi lại mọi lời gọi (không ghi gì lên máy chủ thật):
  N1 câu khuyến cáo sữa mẹ (NĐ 100) trên ảnh bộ sản phẩm: các dòng không đè nhau
  D1 máy chủ sự cố (500 / mất kết nối) nhiều lần -> đơn vẫn chờ, tự gửi khi máy chủ sống lại; từ chối hẳn (422) 3 lần -> "Lỗi gửi"
  D2 bộ nhớ máy đầy -> KHÔNG báo đã tạo đơn, giữ giỏ, không trừ tồn
  D3 dán SĐT dạng +84 912 345 678 -> nhận thành 0912345678
  P1 phiên tư vấn xong trong lúc đang gửi phiên cũ -> không biến mất
  K1 máy mới / máy đang giữ số tồn bịa của bản cũ -> chưa có số tồn, không nhãn "Còn hàng", không chặn lên đơn
  K2 quản trị nhập tồn -> hiện đúng, trừ đúng khi chốt đơn, chặn khi vượt; ô sai thì không lưu
  R1 yêu cầu bổ sung khi chưa nối kho -> nói rõ CHƯA gửi, có nút chép gửi Zalo, không gọi /restock
  R2 đã nối kho: lỗi tạm -> tự gửi lại; gửi được -> "Đã gửi"
  B1 bảng xếp hạng: không tên đồng nghiệp bịa; tải hỏng thì nói rõ + nút Tải lại
  M1 không còn sao / lượt đánh giá / giá mẫu trong mã, tệp xuất không có cột tiền
  S1 service worker không lưu câu trả lời máy chủ
    python tests/test_don_ton_kho_2212.py [thư-mục]   -> phải ĐẠT
    MUT=<kiểu> python tests/test_don_ton_kho_2212.py  -> phải SAI (danh sách ở MUTS)"""
import functools, http.server, json, os, shutil, socketserver, sys, tempfile, threading
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
SRC = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUT = os.environ.get("MUT", ""); res = []


def check(n, ok, det=""):
    res.append(bool(ok)); print(("OK   " if ok else "FAIL ") + n + ("" if ok else "  " + str(det)[:300]))


d = tempfile.mkdtemp()
for it in os.listdir(SRC):
    if it in (".git", "tests", "node_modules", "test app", "docs"): continue
    sp = os.path.join(SRC, it); (shutil.copytree if os.path.isdir(sp) else shutil.copy)(sp, os.path.join(d, it))
idx = os.path.join(d, "index.html"); h = open(idx, encoding="utf-8").read()
MUTS = {
    "dem_moi_loi": ("if(res&&ntRefused(res.st)){", "if(true){"),
    "khong_kiem_luu": ("if(!saveOrders(a)){", "saveOrders(a); if(false){"),
    "sdt_cu": ('S.orderPhone=kidPhone(this.value);if(this.value!==S.orderPhone)this.value=S.orderPhone;', "this.value=this.value.replace(/[^0-9]/g,\\'\\');S.orderPhone=this.value;"),
    "phien_ghi_de": ("lsSet(NT_SQ_KEY,lsGet(NT_SQ_KEY,[]).filter(", "lsSet(NT_SQ_KEY,q.filter("),
    "ton_bia": ("if(!s)s={items:{},at:0};", 'if(!s)s={items:{pedia:{"Lon 800g":30}},at:Date.now()};'),
    "giu_so_cu": ('if(lsGet("nt_stock_v",0)<2){', "if(false){"),
    "restock_404": ('return RESTOCK_URL||""; }', 'return RESTOCK_URL||"/restock"; }'),
    "khong_gui_lai": ("window.addEventListener('online',function(){flushRestocks(true);});", ""),
    "ton_o_sai": ("if(bad){", "if(false){"),
    "chu_de_nhau": ("font-weight:600;font-size:12.5px;line-height:1.45}", "font:600 12.5px/1.45 var(--fb,inherit)}"),
    "nuot_loi_bxh": ('_ntLbErr=ntErrText(typeof e==="number"?e:0);', ""),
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
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"
API = {}


def reset(): API.update(orders=[], sess=[], rs=[], other=[], order=200, rs_st=200, lb=200, hold=False, held=[])


reset()
CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}


def router(r):
    u = r.request.url
    if u.startswith(URL):
        if "/restock" in u or "/api/" in u: API["other"].append(u)
        return r.continue_()
    if r.request.method == "OPTIONS": return r.fulfill(status=204, headers=CORS)
    J = lambda st, o: r.fulfill(status=st, content_type="application/json", headers=CORS, body=json.dumps(o))
    if u.endswith("/nutritie-order"):
        API["orders"].append(json.loads(r.request.post_data or "{}"))
        if API["order"] == 0: return r.abort()
        return J(API["order"], {"ok": True, "ref": "NT-1"} if API["order"] == 200 else {"detail": "x"})
    if u.endswith("/nutritie-session"):
        API["sess"].append(json.loads(r.request.post_data or "{}"))
        if API["hold"]: API["held"].append(r); return
        return J(200, {"ok": True})
    if "kho.test" in u and u.endswith("/restock"):
        API["rs"].append(json.loads(r.request.post_data or "{}")); return J(API["rs_st"], {})
    if u.endswith("/nutritie-leaderboard"): return J(API["lb"], {"items": [{"pg_name": "PG thật", "xp": 50}]} if API["lb"] == 200 else {})
    if "api.wintop.vn" in u: return J(200, {})
    return r.abort()


def fresh(ctx, errs, seed=None):
    pg = ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.route("**/*", router)
    pg.goto(URL); pg.evaluate("s=>{localStorage.clear();localStorage.setItem('nt_pg',JSON.stringify('PG01'));for(var k in s)localStorage.setItem(k,JSON.stringify(s[k]))}", seed or {})
    pg.goto(URL); pg.wait_for_timeout(2300)
    pg.evaluate("""()=>{['splash','login'].forEach(i=>{var s=document.getElementById(i);if(s)s.style.display='none'});
      window.__t=[];var o=toast;toast=function(m){__t.push(String(m));o(m)};window.confirm=function(){return true};window.alert=function(){}}""")
    return pg


LS = "k=>JSON.parse(localStorage.getItem(k))"
TT = lambda pg: " | ".join(pg.evaluate("__t"))
CART = "()=>{S.cart={pedia:2};S.orderVar={};S.orderPhone='0912345678';S.orderName='Lan';go('makeorder')}"
ADMIN = "()=>{adminReady=function(){return true};adminPinIsDefault=function(){return false};S.adminAuthed=true;go('admin')}"

with sync_playwright() as p:
    for eng in ("chromium", "webkit"):
        T = lambda s: f"[{eng}] " + s
        b = getattr(p, eng).launch()
        ctx = b.new_context(viewport={"width": 390, "height": 800}, is_mobile=eng == "chromium", has_touch=True, timezone_id="Asia/Ho_Chi_Minh", service_workers="block", reduced_motion="reduce")
        errs = []

        # ---------- N1: câu khuyến cáo sữa mẹ đọc được ----------
        reset(); pg = fresh(ctx, errs)
        for tab in ("home", "sp"):
            pg.evaluate("t=>go(t)", tab); pg.wait_for_timeout(300)
            v = pg.evaluate("()=>{var e=document.querySelector('.bo-sme'),r=document.createRange();r.selectNodeContents(e);var n=r.getClientRects().length,c=getComputedStyle(e),p=parseFloat(c.paddingTop)+parseFloat(c.paddingBottom);return {dong:n,cao_chu:e.getBoundingClientRect().height-p,co:parseFloat(c.fontSize)}}")
            check(T(f"N1 {tab}: câu “Sữa mẹ…” các dòng không đè nhau"), v["dong"] >= 2 and v["cao_chu"] >= v["dong"] * v["co"] * 1.2, v)
        pg.close()

        # ---------- D1 ----------
        for st in (500, 0):
            reset(); API["order"] = st; pg = fresh(ctx, errs); pg.evaluate(CART); pg.wait_for_timeout(200)
            pg.locator(".mo-cta").click(); pg.wait_for_timeout(500)
            for _ in range(5): pg.evaluate("syncOrders()"); pg.wait_for_timeout(200)
            o = pg.evaluate(LS, "nt_order_queue")[0]; tx = pg.inner_text("body")
            check(T(f"D1 máy chủ lỗi {st or 'mất kết nối'} 6 lần: đơn vẫn chờ gửi"), o["status"] == "cho_gui", o["status"])
            check(T(f"D1 lỗi {st or 'mất kết nối'}: màn đơn nói rõ lý do tiếng Việt + tự gửi lại"), "Chưa gửi được" in tx and "tự gửi lại" in tx and "Failed" not in tx and "HTTP" not in tx, tx[:300])
            API["order"] = 200; pg.evaluate("syncOrders()"); pg.wait_for_timeout(400)
            check(T("D1 máy chủ sống lại: tự gửi xong"), pg.evaluate(LS, "nt_order_queue")[0]["status"] == "cho_xac_nhan")
            pg.close()
        reset(); API["order"] = 422; pg = fresh(ctx, errs); pg.evaluate(CART); pg.locator(".mo-cta").click(); pg.wait_for_timeout(400)
        for _ in range(5): pg.evaluate("syncOrders()"); pg.wait_for_timeout(150)
        check(T("D1 máy chủ từ chối 422: dừng sau 3 lần, ghi Lỗi gửi"), pg.evaluate(LS, "nt_order_queue")[0]["status"] == "loi_gui" and len(API["orders"]) == 3, len(API["orders"]))
        pg.close()

        # ---------- D3 + D2 ----------
        reset(); pg = fresh(ctx, errs); pg.evaluate(ADMIN); pg.wait_for_timeout(300)
        pg.evaluate("S.stkOpen=true;draw()"); pg.wait_for_timeout(200)
        i800 = pg.evaluate("packs('pedia').indexOf(ovar('pedia'))")
        pg.fill(f"#stk_pedia_{i800}", "10"); pg.get_by_role("button", name="Lưu tồn kho").click(); pg.wait_for_timeout(300)
        pg.evaluate("()=>{S.cart={pedia:2};S.orderVar={};S.orderPhone='';go('makeorder')}"); pg.wait_for_timeout(200)
        pg.evaluate("()=>{var e=document.getElementById('mo_phone');e.value='+84 912 345 678';e.dispatchEvent(new Event('input',{bubbles:true}))}")
        check(T("D3 dán +84 912 345 678 -> 0912345678"), pg.input_value("#mo_phone") == "0912345678" and pg.evaluate("S.orderPhone") == "0912345678", pg.input_value("#mo_phone"))
        pg.evaluate("""()=>{var o=Storage.prototype.setItem;window.__o=o;__t.length=0;Storage.prototype.setItem=function(k,v){if(k==='nt_order_queue')throw new DOMException('full','QuotaExceededError');return o.call(this,k,v)}}""")
        pg.locator(".mo-cta").click(); pg.wait_for_timeout(400)
        check(T("D2 bộ nhớ đầy: không báo đã tạo đơn"), "Đã tạo đơn" not in TT(pg) and "CHƯA" in TT(pg), TT(pg))
        check(T("D2 giỏ giữ nguyên, không trừ tồn"), pg.evaluate("S.cart.pedia") == 2 and pg.evaluate("stockLevel('pedia')") == 10, (pg.evaluate("S.cart"), pg.evaluate("stockLevel('pedia')")))
        pg.evaluate("()=>{Storage.prototype.setItem=window.__o}"); pg.locator(".mo-cta").click(); pg.wait_for_timeout(500)

        # ---------- K2 ----------
        check(T("K2 chốt được đơn thì trừ tồn 10 -> 8"), pg.evaluate("stockLevel('pedia')") == 8, pg.evaluate("stockLevel('pedia')"))
        pg.evaluate("()=>{__t.length=0;S.cart={pedia:9};S.orderPhone='0912345678';go('makeorder')}"); pg.wait_for_timeout(200)
        pg.locator(".mo-cta").click(); pg.wait_for_timeout(300)
        check(T("K2 vượt tồn đã nhập: chặn và nói còn 8"), "chỉ còn 8" in TT(pg), TT(pg))
        pg.evaluate(ADMIN); pg.evaluate("S.stkOpen=true;draw()"); pg.wait_for_timeout(200)
        pg.fill(f"#stk_pedia_{i800}", "-3"); pg.evaluate("__t.length=0"); pg.get_by_role("button", name="Lưu tồn kho").click(); pg.wait_for_timeout(250)
        check(T("K2 nhập số âm: không lưu, báo ô sai"), pg.evaluate("stockLevel('pedia')") == 8 and "chưa đúng" in TT(pg), (pg.evaluate("stockLevel('pedia')"), TT(pg)))
        hh = pg.evaluate("[...document.querySelectorAll('.stk-r input,.stk-d summary')].map(e=>Math.round(e.getBoundingClientRect().height))")
        check(T("K2 ô nhập ≥ 44px, không tràn ngang"), min(hh) >= 44 and pg.evaluate("document.documentElement.scrollWidth<=innerWidth"), hh[:4])
        pg.close()

        # ---------- K1 ----------
        for nm, seed in (("máy mới", {}), ("máy đang giữ số bịa bản cũ", {"nt_stock": {"items": {"pedia": {"Lon 800g": 0}, "colostrum": {"Lốc 110ml": 0}}, "at": 1}})):
            reset(); pg = fresh(ctx, errs, seed)
            check(T(f"K1 {nm}: chưa có số tồn nào"), pg.evaluate("PRODUCTS.every(p=>stockLevel(p.id)==null)"), pg.evaluate("PRODUCTS.map(p=>stockLevel(p.id))"))
            pg.evaluate("()=>{S.cart={pedia:60};S.orderVar={};S.orderPhone='0912345678';go('makeorder')}"); pg.wait_for_timeout(200); pg.locator(".mo-cta").click(); pg.wait_for_timeout(300)
            check(T(f"K1 {nm}: lên đơn 60 lon không bị số bịa chặn"), "Đã tạo đơn" in TT(pg), TT(pg))
            pg.evaluate("go('stock')"); pg.wait_for_timeout(200); tx = pg.inner_text("#view")
            check(T(f"K1 {nm}: màn Tồn kho ghi chưa nhập"), "chưa nhập tồn kho" in tx and "Còn hàng" not in tx and "ô phỏng" not in tx, tx[:200])
            pg.close()

        # ---------- P1 ----------
        reset(); API["hold"] = True; pg = fresh(ctx, errs)
        pg.evaluate("()=>{_ntOnline=function(){return true};lsSet(NT_SQ_KEY,[{clientId:'s1',pg:'x'}]);_ntSFlushing=false;flushNtSess()}"); pg.wait_for_timeout(300)
        pg.evaluate("()=>{var q=lsGet(NT_SQ_KEY,[]);q.push({clientId:'s2',pg:'x'});lsSet(NT_SQ_KEY,q)}")
        for r in API["held"]: r.fulfill(status=200, content_type="application/json", headers=CORS, body='{"ok":true}')
        pg.wait_for_timeout(400); q = [x["clientId"] for x in pg.evaluate(LS, "nt_sess_queue_v1")]
        check(T("P1 phiên mới trong lúc gửi không biến mất"), q == ["s2"], q); pg.close()

        # ---------- R1 ----------
        reset(); pg = fresh(ctx, errs); pg.evaluate(ADMIN); pg.evaluate("()=>{S.rcart={pedia:6};draw()}"); pg.wait_for_timeout(250)
        pg.get_by_role("button", name="Lưu yêu cầu bổ sung").click(); pg.wait_for_timeout(400); t = TT(pg); tx = pg.inner_text("#view")
        check(T("R1 chưa nối kho: nói rõ CHƯA gửi, không gọi /restock"), "CHƯA gửi" in t and "Đã gửi" not in t and not API["other"], (t, API["other"]))
        check(T("R1 yêu cầu ghi “Lưu trên máy — chưa gửi” + nút chép"), "chưa gửi" in tx and "Chép gửi Zalo" in tx, tx[-400:])
        pg.evaluate("()=>{window.__c='';Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:function(t){window.__c=t;return Promise.resolve()}}})}")
        pg.get_by_role("button", name="Chép gửi Zalo").first.click(); pg.wait_for_timeout(200); c = pg.evaluate("__c")
        check(T("R1 nội dung chép đủ tên hàng + số lượng + người lập"), "Pedia" in c and "6 đơn vị" in c and "PG01" in c, c); pg.close()

        # ---------- R2 ----------
        reset(); API["rs_st"] = 503; pg = fresh(ctx, errs); pg.evaluate("saveInteg({provider:'KiotViet',baseUrl:'https://kho.test',shopId:'1',apiKey:'',enabled:true})")
        pg.evaluate(ADMIN); pg.evaluate("()=>{S.rcart={pedia:6};draw()}"); pg.wait_for_timeout(250)
        pg.get_by_role("button", name="Gửi yêu cầu bổ sung").click(); pg.wait_for_timeout(500)
        check(T("R2 kho sự cố: giữ chờ gửi, báo chưa gửi được"), pg.evaluate(LS, "nt_restock")[0]["status"] == "cho_gui" and "Chưa gửi được" in TT(pg), TT(pg))
        API["rs_st"] = 200; pg.evaluate("window.dispatchEvent(new Event('online'))"); pg.wait_for_timeout(600)
        check(T("R2 có mạng lại: tự gửi, cùng mã yêu cầu"), pg.evaluate(LS, "nt_restock")[0]["status"] == "da_gui" and len({x["id"] for x in API["rs"]}) == 1, API["rs"]); pg.close()

        # ---------- B1 ----------
        reset(); API["lb"] = 500; pg = fresh(ctx, errs); pg.evaluate("()=>{_ntOnline=function(){return true};go('rank')}"); pg.wait_for_timeout(700); tx = pg.inner_text("#view")
        check(T("B1 máy chủ lỗi: nói chưa tải được, không đồng nghiệp bịa"), "Chưa tải được bảng" in tx and "Nguyễn Thị Hương" not in tx and "ô phỏng" not in tx, tx[-500:])
        API["lb"] = 200; pg.get_by_role("button", name="Tải lại").click(); pg.wait_for_timeout(600); tx = pg.inner_text("#view")
        check(T("B1 bấm Tải lại: ra bảng thật"), "PG thật" in tx, tx[-300:])
        check(T("Không lỗi JavaScript"), not errs, errs[:3]); b.close()

# ---------- M1 + S1 ----------
check("M1 không còn sao / lượt đánh giá bịa, số tồn bịa, đồng nghiệp bịa", not any(w in h for w in ("var RATING=", "var REVIEWS=", "STOCK_SEED", "NT_PEERS")))
check("M1 tệp xuất không có cột tiền tính từ giá mẫu", '"Tổng chi"' not in h and '"SP","Tổng"' not in h)
check("M1 gợi ý PIN khớp luật ≥ 6 ký tự", "≥ 4 số" not in h and "≥ 6 ký tự" in h)
sw = open(os.path.join(SRC, "sw.js"), encoding="utf-8").read()
check("S1 service worker bỏ qua máy chủ khác + /api/", "origin!==self.location.origin" in sw and '"/api/"' in sw)
check("S1 tệp QR nằm trong bộ mất mạng", "qr.min.js" in sw)
print(f"\nTỔNG {sum(res)} / {len(res)}")
sys.exit(0 if all(res) else 1)
