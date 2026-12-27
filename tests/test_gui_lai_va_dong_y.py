# -*- coding: utf-8 -*-
"""Phép thử Nutritie — SỬA SỐ ĐO GỬI LẠI, HỎI ĐỒNG Ý KHI BÉ CHƯA RÕ NGÀY SINH, BÁO LỖI GỬI (27/12/2026). Hàm thật của app, máy chủ GIẢ.
    python tests/test_gui_lai_va_dong_y.py            -> phải ĐẠT
    MUT=<kiểu> python tests/test_gui_lai_va_dong_y.py -> phải SAI (danh sách ở MUTS)"""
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
    "gui_mot_lan": ("if(S._sessSent===ky)return;", "if(S._sessSent)return;"),
    "gui_mai": ("if(S._sessSent===ky)return;", ""),
    "nuot_ban_moi": ('return x.clientId+"|"+((x.payload&&x.payload.rev)||0);', "return x.clientId;"),
    "be_khong_hoi": ("if(kidChild()){if(S.user.consent==null){", "if(kidChild()&&S.user.dob){if(S.user.consent==null){"),
    "an_khung": (" h+='<div class=\"nt-consent\"", " if(ok)h+='<div class=\"nt-consent\""),
    "loi_im": ("_ntSErr=loi;", ""),
    "ma_sai_im": ("o.maSai=!!res.maSai;", ""),
    "nhap_mat_ma": ('S._sessId=s.sid||"";', 'S._sessId="";'),
}
if MUT:
    if MUT not in MUTS or MUTS[MUT][0] not in h: sys.exit("[DUNG] không cài được kiểu lỗi " + MUT)
    h = h.replace(*MUTS[MUT])
open(idx, "w", encoding="utf-8").write(h)


class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), functools.partial(Q, directory=d)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
URL = f"http://127.0.0.1:{srv.server_address[1]}/"; API = {"orders": [], "sess": []}; CD = {"st": 200, "cham": 0, "sai": False}
CORS = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*"}


def router(r):
    u = r.request.url
    if u.startswith(URL): return r.continue_()
    if "api.wintop.vn" not in u: return r.abort()
    if r.request.method == "OPTIONS": return r.fulfill(status=204, headers=CORS)
    if u.endswith("nutritie-order"): API["orders"].append(1)
    if u.endswith("session"):
        API["sess"].append(json.loads(r.request.post_data or "{}"))
        if CD["cham"]: pg.wait_for_timeout(CD["cham"])
        return r.fulfill(status=CD["st"], content_type="application/json", headers=CORS, body='{"ok":true}')
    return r.fulfill(status=200, content_type="application/json", headers=CORS, body=json.dumps({"ok": True, "ref": "X1", "npp_sai": CD["sai"]}))


with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 844}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.route("**/*", router)
    pg.goto(URL); pg.evaluate("()=>{localStorage.clear();localStorage.setItem('nt_pg',JSON.stringify('PG01'))}"); pg.goto(URL); pg.wait_for_timeout(2300)
    pg.evaluate("()=>{['splash','login'].forEach(i=>{var s=document.getElementById(i);if(s)s.style.display='none'});window.confirm=()=>true}")
    pg.evaluate("()=>{window._ntOnline=()=>true;window.__t=[];var t0=toast;toast=m=>{__t.push(m);t0(m)}}")
    cho = lambda: pg.wait_for_timeout(400)  # noqa: E731
    # 1. bé chưa rõ ngày sinh vẫn phải hỏi đồng ý + SĐT
    pg.evaluate("()=>{startTV();S.user.obj='tre_1_10';S.user.gender='Nam';draw()}")
    check("bé chưa có ngày sinh: vẫn hiện câu xin phép", pg.locator(".nt-consent").count() == 1 and "gọi lại tư vấn" in pg.inner_text(".nt-consent"))
    x = pg.evaluate("()=>{__t.length=0;next1();return [S.step,__t.join()]}")
    check("chưa hỏi khách -> không cho qua bước 2", x[0] == 1 and "Hỏi khách trước" in x[1], x)
    pg.click("text=Khách đồng ý"); x = pg.evaluate("()=>{__t.length=0;next1();return [S.step,__t.join()]}")
    check("đồng ý mà chưa có SĐT -> không cho qua", x[0] == 1 and "SĐT" in x[1], x)
    pg.fill("#kid_phone", "0912 000 001"); pg.evaluate("()=>next1()")
    check("đủ SĐT -> qua bước 2", pg.evaluate("()=>S.step") == 2)
    # 2. xem kết quả -> gửi; vẽ lại không gửi thêm; quay lại sửa cân nặng -> gửi bản mới cùng mã
    pg.evaluate("()=>{S.m={age:'3',w:'12',h:'92'};next2()}"); pg.evaluate("()=>{S.step=4;draw()}"); cho(); s1 = list(API["sess"])
    check("xem kết quả: gửi 1 phiên, có tuổi theo tháng dù thiếu ngày sinh", len(s1) == 1 and s1[0]["payload"]["thang"] == 36 and s1[0]["payload"]["goi"] is True and s1[0]["phone"] == "0912000001", s1)
    pg.evaluate("()=>{draw();draw()}"); cho()
    check("vẽ lại màn kết quả: không gửi thêm", len(API["sess"]) == 1, len(API["sess"]))
    pg.evaluate("()=>{S.step=2;S.m.w='14';next2();S.step=4;draw()}"); cho(); s2 = API["sess"][-1]
    check("sửa cân nặng: gửi bản mới, cùng mã phiên, số bản lớn hơn", len(API["sess"]) == 2 and s2["clientId"] == s1[0]["clientId"] and s2["payload"]["m"]["w"] == "14" and s2["payload"]["rev"] > s1[0]["payload"]["rev"], API["sess"])
    # 3. sửa trong lúc bản cũ đang gửi -> bản mới không bị nuốt
    CD["cham"] = 700; pg.evaluate("()=>{S.m.w='15';draw();setTimeout(()=>{S.m.w='16';draw()},150)}"); pg.wait_for_timeout(1300); CD["cham"] = 0
    pg.evaluate("()=>flushNtSess()"); cho()
    check("sửa lúc bản cũ đang gửi: bản cuối vẫn tới máy chủ", API["sess"][-1]["payload"]["m"]["w"] == "16" and pg.evaluate("()=>lsGet(NT_SQ_KEY,[]).length") == 0, [x["payload"]["m"]["w"] for x in API["sess"]])
    # 4. thoát app mở lại nháp -> vẫn là phiên cũ
    ma = pg.evaluate("()=>{saveSess();var a=S._sessId;S._sessId='';resumeSess();return [a,S._sessId]}")
    check("mở lại nháp: giữ mã phiên, không đẻ phiên mới", ma[0] and ma[0] == ma[1], ma)
    # 5. máy chủ lỗi -> báo ở màn Đơn hàng, có lại thì hết
    CD["st"] = 500; pg.evaluate("()=>{S.m.w='17';S.step=4;S.tab='tuvan';draw()}"); cho(); pg.evaluate("()=>go('orders')")
    t = pg.inner_text("body"); check("gửi phiên hỏng: màn Đơn hàng nói rõ còn mấy phiên kẹt", "1 phiên tư vấn chưa về hệ thống" in t and "500" in t, t[:300])
    CD["st"] = 200; pg.evaluate("()=>flushNtSess()"); cho(); pg.evaluate("()=>draw()")
    check("máy chủ chạy lại: tự gửi, hết báo", "chưa về hệ thống" not in pg.inner_text("body"))
    # 6. mã NPP không còn dùng được
    don = """i=>{saveOrders([{id:i,pg:'PG01',name:'A',phone:'0912000009',items:[{sku:'pedia',qty:1,pack:'',name:'P',e:''}],at:Date.now(),status:'cho_gui',tries:0}]);syncOrders()}"""
    CD["sai"] = True; pg.evaluate(don, "D1"); cho(); pg.evaluate("()=>go('orders')"); t = pg.inner_text("body")
    check("mã NPP hỏng: thẻ đơn nói đơn về công ty, chưa về NPP", "chưa về NPP của bạn" in t, t[:400])
    if os.environ.get("ANH"): pg.screenshot(path=os.environ["ANH"])
    CD["sai"] = False; pg.evaluate(don, "D2"); cho(); pg.evaluate("()=>draw()")
    check("mã đúng: không báo nhầm", "chưa về NPP của bạn" not in pg.inner_text("body"))
    pg.evaluate("()=>{startTV();S.user.obj='tre_0_12';S.user.gender='Nữ';draw()}"); pg.click("text=Khách không đồng ý"); pg.evaluate("()=>next1()")
    check("không đồng ý: vẫn tư vấn bình thường", pg.evaluate("()=>[S.step,S.user.phone]") == [2, ""])
    check("không lỗi trang", not errs, errs)
    b.close()
srv.shutdown()
print(f"TỔNG {sum(res)} / {len(res)}"); sys.exit(0 if all(res) else 1)
