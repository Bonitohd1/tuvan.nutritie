# -*- coding: utf-8 -*-
"""Phép thử Nutritie — KHÁCH MỚI LÀ ĐƠN MỚI (27/12/2026, rà luồng 2 app). Bấm hàm thật của app, máy chủ GIẢ, không gọi ra ngoài.
  A bấm Lên đơn rồi bỏ dở, B vào tư vấn -> đơn B không mang tên / SĐT / hàng của A · đồng ý lưu thì điền sẵn SĐT, tên bé KHÔNG thành tên người mua
  không đồng ý lưu -> phiên gửi về không có tên, SĐT · đơn gửi đi có tên khách + địa chỉ giao · bấm đúp Chốt đơn không hoàn tất nhầm đơn khác
    python tests/test_khach_moi_don_moi.py            -> phải ĐẠT
    MUT=<kiểu> python tests/test_khach_moi_don_moi.py -> phải SAI (danh sách ở MUTS)"""
import functools, http.server, json, os, shutil, socketserver, sys, tempfile, threading
from playwright.sync_api import sync_playwright

sys.stdout.reconfigure(encoding="utf-8")
SRC = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MUT = os.environ.get("MUT", ""); res = []


def check(n, ok, det=""):
    res.append(bool(ok)); print(("OK   " if ok else "FAIL ") + n + ("" if ok else "  " + str(det)[:300]))


d = tempfile.mkdtemp()
for it in os.listdir(SRC):
    if it in (".git", "tests", "node_modules", "test app", "docs") or it.startswith("index.backup"): continue
    sp = os.path.join(SRC, it); (shutil.copytree if os.path.isdir(sp) else shutil.copy)(sp, os.path.join(d, it))
idx = os.path.join(d, "index.html"); h = open(idx, encoding="utf-8").read()
MUTS = {
    "giu_nguoi_cu": ("function donMoi(){S.cart={};", "function donMoi(){return;S.cart={};"),
    "cong_don": ("if(P(id)&&!S.cart[id])S.cart[id]=1;", "if(P(id))S.cart[id]=(S.cart[id]||0)+1;"),
    "ten_be": ('S.orderName=kidChild()?"":', "S.orderName=false?'':"),
    "gui_ten_khong_dong_y": ('buyerName:(S.user.consent===true?(S.user.name||""):"")', 'buyerName:(S.user.name||"")'),
    "mat_dia_chi": ('name:o.name||"",addr:o.addr||"",', ""),
    "bam_dup": ("if(Date.now()-(S._chotLuc||0)<1200)return;", ""),
}
if MUT:
    if MUT not in MUTS or MUTS[MUT][0] not in h: sys.exit("[DUNG] không cài được kiểu lỗi " + MUT)
    h = h.replace(*MUTS[MUT])
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"; API = {"orders": [], "sess": []}
CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}


def router(r):
    u = r.request.url
    if u.startswith(URL): return r.continue_()
    if "api.wintop.vn" not in u: return r.abort()
    if r.request.method == "OPTIONS": return r.fulfill(status=204, headers=CORS)
    if r.request.method == "POST":
        for duoi, k in (("order", "orders"), ("orders", "orders"), ("session", "sess")):
            if u.endswith(duoi): API[k].append(json.loads(r.request.post_data or "{}"))
    return r.fulfill(status=200, content_type="application/json", headers=CORS, body='{"ok":true,"ref":"X1"}')


TV = """([obj,n,ph,ok])=>{S.user.obj=obj;S.user.name=n;S.user.phone=ph;S.user.consent=ok;orderFromRec(['pedia']);return {t:S.orderName,p:S.orderPhone,c:S.cart}}"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.route("**/*", router)
    pg.goto(URL); pg.evaluate("()=>{localStorage.clear();localStorage.setItem('nt_pg',JSON.stringify('PG01'))}"); pg.goto(URL); pg.wait_for_timeout(2300)
    pg.evaluate("()=>{['splash','login'].forEach(i=>{var s=document.getElementById(i);if(s)s.style.display='none'});window.confirm=()=>true}")
    lon = pg.evaluate("()=>OBJS.map(o=>o.v||o.k||o.id||o[0]).filter(v=>v&&String(v).indexOf('tre_')!==0)[0]")
    pg.evaluate("()=>startTV()")
    x = pg.evaluate(TV, [lon, "Cô Lan", "0912000001", True])
    check("người lớn đồng ý lưu -> đơn điền sẵn tên, SĐT", x == {"t": "Cô Lan", "p": "0912000001", "c": {"pedia": 1}}, (lon, x))
    x = pg.evaluate(TV, [lon, "Cô Lan", "0912000001", True])
    check("bấm Lên đơn lần hai không cộng dồn", x["c"] == {"pedia": 1}, x)
    pg.evaluate("()=>startTV()")
    x = pg.evaluate("()=>[S.orderName,S.orderPhone,S.orderAddr,Object.keys(S.cart).length]")
    check("sang khách mới -> đơn trống", x == ["", "", "", 0], x)
    x = pg.evaluate(TV, ["tre_1_10", "Bé Bo", "0912000002", True])
    check("tư vấn cho bé: điền SĐT, KHÔNG lấy tên bé làm tên người mua", x["t"] == "" and x["p"] == "0912000002", x)
    pg.evaluate("()=>startTV()")
    x = pg.evaluate(TV, ["tre_1_10", "Bé Na", "", False]); pg.evaluate("()=>{window._ntOnline=()=>true;S._sessSent=false;sendTvSession()}"); pg.wait_for_timeout(500)   # app cố ý không gửi khi chạy ở localhost
    s = API["sess"][-1] if API["sess"] else None
    check("không đồng ý lưu -> đơn trống SĐT, phiên gửi về không có tên, SĐT", x["p"] == "" and s and s["buyerName"] == "" and s["phone"] == "" and "Bé Na" not in json.dumps(s, ensure_ascii=False), (x, s))
    x = pg.evaluate("""()=>{saveOrders([{id:'CU1',pg:'PG01',name:'Khách khác',phone:'0912000009',items:[{sku:'pedia',qty:1,pack:''}],at:1,status:'da_gui',tries:0}]);
      S.orderPhone='0912000003';S.orderName='Chị Hoa';S.orderAddr='1 phố Thử';chotDon();markDone('CU1');return orders().filter(o=>o.id==='CU1')[0].status}""")
    check("bấm đúp Chốt đơn: đơn của khách khác không bị đánh Hoàn tất", x != "hoan_tat", x)
    pg.wait_for_timeout(1500)
    o = API["orders"][-1] if API["orders"] else {}
    check("đơn gửi về có tên khách + địa chỉ giao", (o.get("name"), o.get("addr"), o.get("phone")) == ("Chị Hoa", "1 phố Thử", "0912000003"), o)
    check("sau đó bấm Hoàn tất vẫn chạy", pg.evaluate("()=>{markDone('CU1');return orders().filter(o=>o.id==='CU1')[0].status}") == "hoan_tat")
    check("không lỗi trang", not errs, errs)
    b.close()
srv.shutdown()
print(f"TỔNG {sum(res)} / {len(res)}"); sys.exit(0 if all(res) else 1)
