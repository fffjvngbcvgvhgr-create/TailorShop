from pathlib import Path

p = Path("index.html")
s = p.read_text(encoding="utf-8")

changes = [
    ('<title>أنس أحمد الخياط</title>',
     '<title>مساعد الخياط - دفتر التسجيلات</title>'),
    ('<h1>✂ أنس أحمد الخياط</h1>',
     '<h1 id="appBrandTitle">✂ دفتر التسجيلات</h1>'),
    ('<div class="sub">دفتر الخياطة الذكي</div>',
     '<div class="sub" id="appShopSubtitle">دفتر الخياطة الذكي</div>'),
    ('<footer>أنس أحمد الخياط — دفتر الزبائن والمقاسات</footer>',
     '<footer>دفتر التسجيلات — دفتر الزبائن والمقاسات</footer>'),
    ('      <h2>⚙️ إعدادات الموقع</h2>',
'''      <h2>⚙️ إعدادات الموقع</h2>
      <div class="panel" id="identitySettings">
        <h3>بيانات صاحب المحل</h3>
        <p class="small">اكتب اسم الخياط واسم المحل مرة واحدة.</p>
        <label for="tailorOwnerName">اسم الخياط</label>
        <input id="tailorOwnerName" maxlength="50" placeholder="اسم الخياط">
        <label for="tailorShopName">اسم المحل</label>
        <input id="tailorShopName" maxlength="60" placeholder="اسم المحل">
        <button class="primary save" id="saveIdentityButton" onclick="saveIdentity()">حفظ البيانات</button>
        <p class="small" id="identityStatus"></p>
      </div>
      <div class="panel"><strong>المطوّر: علي أحمد علي</strong></div>''')
]

for old, new in changes:
    if old not in s:
        raise SystemExit("لم يتم العثور على النص المطلوب، لم يُحفظ أي تعديل: " + old[:60])
    s = s.replace(old, new, 1)

css = """
#identitySettings label{display:block;margin:10px 0 6px;font-weight:bold}
#identitySettings input{margin-bottom:6px}
#identitySettings .save{width:100%;margin-top:12px}
#identitySettings input:disabled{background:#eee;color:#555;opacity:1}
"""
if "</style>" not in s:
    raise SystemExit("نهاية CSS غير موجودة")
s = s.replace("</style>", css + "\n</style>", 1)

js = r'''
const identityKey = "TailorShopIdentityV1";

function getIdentity(){
  try{
    const d = JSON.parse(localStorage.getItem(identityKey) || "null");
    if(d && typeof d.owner==="string" && typeof d.shop==="string" && d.owner.trim() && d.shop.trim()) return d;
  }catch(e){}
  return null;
}

function applyIdentity(){
  const d = getIdentity();
  if(!d) return;
  document.getElementById("appBrandTitle").textContent = "✂ " + d.owner;
  document.getElementById("appShopSubtitle").textContent = d.shop;
  document.title = d.owner + " - " + d.shop;
}

function renderIdentitySettings(){
  const owner = document.getElementById("tailorOwnerName");
  const shop = document.getElementById("tailorShopName");
  const button = document.getElementById("saveIdentityButton");
  const status = document.getElementById("identityStatus");
  const d = getIdentity();
  if(d){
    owner.value = d.owner;
    shop.value = d.shop;
    owner.disabled = true;
    shop.disabled = true;
    button.hidden = true;
    status.textContent = "تم حفظ الاسم واسم المحل ولا يمكن تعديلهما من التطبيق.";
  }
}

function saveIdentity(){
  if(getIdentity()){
    alert("تم حفظ البيانات من قبل.");
    renderIdentitySettings();
    return;
  }
  const owner = document.getElementById("tailorOwnerName").value.trim();
  const shop = document.getElementById("tailorShopName").value.trim();
  if(!owner || !shop){
    alert("اكتب اسم الخياط واسم المحل أولاً.");
    return;
  }
  try{
    localStorage.setItem(identityKey, JSON.stringify({owner, shop}));
  }catch(e){
    alert("تعذر حفظ البيانات في المتصفح.");
    return;
  }
  applyIdentity();
  renderIdentitySettings();
  alert("تم حفظ البيانات.");
}
'''

marker = 'const storageKey = "AnasTailorCustomers";'
if marker not in s:
    raise SystemExit("مفتاح بيانات الزبائن غير موجود")
s = s.replace(marker, js + "\n" + marker, 1)

old = 'if(page==="settings") renderThemeChoices();'
if old not in s:
    raise SystemExit("موضع إعدادات الألوان غير موجود")
s = s.replace(old, 'if(page==="settings"){renderThemeChoices();renderIdentitySettings();}', 1)

old = 'applyTheme();\n\nfunction renderCustomers(){'
if old not in s:
    raise SystemExit("موضع تشغيل التطبيق غير موجود")
s = s.replace(old, 'applyTheme();\napplyIdentity();\n\nfunction renderCustomers(){', 1)

backup = "index.html.before-identity-final"
if not Path(backup).exists():
    import shutil
    shutil.copy2(p, backup)

p.write_text(s, encoding="utf-8")
print("نجح تعديل الصفحة.")
