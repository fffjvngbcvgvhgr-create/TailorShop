from pathlib import Path
import re, sys

p = Path("index.html")
s = p.read_text(encoding="utf-8")

required = [
    'id="customersPage"',
    'id="formPage"',
    'id="patternOverlay"',
    'function showPage(page){',
    'function deleteCustomer(id){',
    'function renderCustomers(){',
    'const storageKey = "AnasTailorCustomers";'
]
for item in required:
    if item not in s:
        sys.exit("توقف: لم أجد الجزء المطلوب: " + item)

# Add settings navigation
old = '''    <button id="navNew" onclick="newCustomer()">＋ زبون جديد</button>
  </nav>'''
new = '''    <button id="navNew" onclick="newCustomer()">＋ زبون جديد</button>
    <button id="navSettings" onclick="showPage('settings')">⚙️ الإعدادات</button>
  </nav>'''
assert old in s
s = s.replace(old, new, 1)

# Add settings page
old = '''  <section id="formPage" class="hidden">'''
new = '''  <section id="settingsPage" class="hidden">
    <div class="panel">
      <h2>⚙️ إعدادات الموقع</h2>
      <h3>حماية حذف الزبائن</h3>
      <p class="small" id="settingsPatternStatus">لم يتم ضبط نمط حماية بعد</p>
      <button class="primary save" onclick="beginPatternChange()">ضبط أو تغيير نمط الحماية</button>
      <h3 style="margin-top:22px">ألوان الموقع</h3>
      <div id="themeChoices" class="theme-choices"></div>
      <button class="save" onclick="showPage('customers')">رجوع للزبائن</button>
    </div>
  </section>

  <section id="formPage" class="hidden">'''
assert old in s
s = s.replace(old, new, 1)

# Replace old pattern modal
a = s.index('<div id="patternOverlay"')
b = s.index('</div>', s.index('</div>', s.index('</div>', a)+6)+6)+6
# Find the exact outer closing div before footer
footer = s.index('<footer>', a)
modal_end = s.rfind('</div>', a, footer) + len('</div>')
modal = '''<div id="patternOverlay" class="pattern-overlay">
  <div class="pattern-box">
    <h2 id="patternTitle">🔐 نمط الحماية</h2>
    <p id="patternHelp">اسحب إصبعك بين أربع نقاط أو أكثر لرسم النمط</p>
    <svg id="patternSvg" viewBox="0 0 300 300" role="img" aria-label="شبكة رسم نمط الحماية">
      <polyline id="patternLine" points="" fill="none" stroke="#b28b50" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
      <g id="patternPoints"></g>
    </svg>
    <div id="patternStatus" class="pattern-status">ابدأ الرسم</div>
    <button type="button" class="primary" onclick="finishPattern()">تأكيد الرسم</button>
    <button type="button" onclick="resetPattern()">إعادة الرسم</button>
    <button type="button" class="danger" onclick="closePattern()">إلغاء</button>
  </div>
</div>'''
s = s[:a] + modal + s[modal_end:]

# Add gesture styling and themes
s = s.replace('''</style>''', '''
.pattern-box svg{width:100%;max-width:300px;display:block;margin:12px auto;touch-action:none;background:#fff;border-radius:18px}
.pattern-box svg circle{fill:#fff;stroke:#8e806e;stroke-width:4}
.pattern-box svg circle.active{fill:#c9b18a;stroke:#4b433b;stroke-width:5}
.pattern-box svg text{font-size:13px;fill:#4b433b;text-anchor:middle;dominant-baseline:middle;pointer-events:none}
.theme-choices{display:grid;grid-template-columns:repeat(3,1fr);gap:9px}
.theme-choice{border:2px solid #ddd;border-radius:12px;padding:12px 5px;background:#fff}
.theme-swatch{display:block;height:22px;border-radius:7px;margin-bottom:6px}
body[data-theme="red"]{--main:#8d3535;--accent:#d99b91;--paper:#f4e8e5}
body[data-theme="green"]{--main:#315d49;--accent:#9abda5;--paper:#e8f0e9}
body[data-theme="blue"]{--main:#34577e;--accent:#9bb9d8;--paper:#e8eef5}
body[data-theme="gold"]{--main:#4b433b;--accent:#c9b18a;--paper:#e9e3d9}
body[data-theme="purple"]{--main:#59446f;--accent:#b7a0d0;--paper:#eee8f3}
body[data-theme="black"]{--main:#252525;--accent:#888;--paper:#dedede}
body[data-theme="orange"]{--main:#92501f;--accent:#e3ad72;--paper:#f5eadc}
body[data-theme="pink"]{--main:#884d69;--accent:#d9a5bb;--paper:#f4e8ee}
body[data-theme="teal"]{--main:#286a70;--accent:#91c6c6;--paper:#e5f0ef}
body[data-theme="navy"]{--main:#263d61;--accent:#91a8ce;--paper:#e7ebf3}
body[data-theme="brown"]{--main:#62452f;--accent:#c5a17d;--paper:#eee5dc}
body{background-color:var(--paper,#e9e3d9);background-image:linear-gradient(135deg,var(--paper,#f2ede5),#e4ddd2)}
header{background:var(--main,#4b433b)}
nav button.active,.primary{background:var(--accent,#c9b18a)}
</style>''', 1)

# Replace showPage function
start = s.index('function showPage(page){')
end = s.index('\nfunction buildFields(){', start)
s = s[:start] + '''function showPage(page){
  if(page==="customers" || page==="favorites") currentListMode=page;
  document.getElementById("customersPage").classList.toggle("hidden",page!=="customers" && page!=="favorites");
  document.getElementById("formPage").classList.toggle("hidden",page!=="form");
  document.getElementById("settingsPage").classList.toggle("hidden",page!=="settings");
  document.getElementById("navCustomers").classList.toggle("active",page==="customers");
  document.getElementById("navFavorites").classList.toggle("active",page==="favorites");
  document.getElementById("navNew").classList.toggle("active",page==="form");
  document.getElementById("navSettings").classList.toggle("active",page==="settings");
  if(page==="customers" || page==="favorites") renderCustomers();
  if(page==="settings") renderThemeChoices();
}
''' + s[end:]

# Replace pattern functions
start = s.index('function deleteCustomer(id){')
end = s.index('\nfunction renderCustomers(){', start)
s = s[:start] + '''
const patternKey="AnasTailorPatternV1";
const themeKey="AnasTailorThemeV1";
let patternMode="delete", patternStage="", patternFirst=[], patternNow=[];
let pendingPatternValue=null, patternDrawing=false;

function getSavedPattern(){
  try{
    const p=JSON.parse(localStorage.getItem(patternKey)||"null");
    return Array.isArray(p)&&p.length>=4?p:null;
  }catch(e){return null;}
}
function makePatternGrid(){
  const g=document.getElementById("patternPoints");
  g.innerHTML="";
  for(let i=1;i<=9;i++){
    const x=50+((i-1)%3)*100, y=50+Math.floor((i-1)/3)*100;
    const c=document.createElementNS("http://www.w3.org/2000/svg","circle");
    c.setAttribute("cx",x);c.setAttribute("cy",y);c.setAttribute("r",17);
    c.dataset.point=i;g.append(c);
    const t=document.createElementNS("http://www.w3.org/2000/svg","text");
    t.setAttribute("x",x);t.setAttribute("y",y);t.textContent=i;g.append(t);
  }
}
function resetPattern(){
  patternNow=[];
  document.getElementById("patternLine").setAttribute("points","");
  document.querySelectorAll("#patternPoints circle").forEach(c=>c.classList.remove("active"));
  document.getElementById("patternStatus").textContent="ابدأ الرسم";
}
function pointFromEvent(e){
  const svg=document.getElementById("patternSvg");
  const r=svg.getBoundingClientRect();
  const x=(e.clientX-r.left)*300/r.width, y=(e.clientY-r.top)*300/r.height;
  let best=0,dist=Infinity;
  for(let i=1;i<=9;i++){
    const px=50+((i-1)%3)*100,py=50+Math.floor((i-1)/3)*100;
    const d=Math.hypot(x-px,y-py);
    if(d<dist){dist=d;best=i;}
  }
  return dist<29?best:0;
}
function addPatternPoint(n){
  if(!n||patternNow.includes(n))return;
  patternNow.push(n);
  const pts=patternNow.map(i=>`${50+((i-1)%3)*100},${50+Math.floor((i-1)/3)*100}`).join(" ");
  document.getElementById("patternLine").setAttribute("points",pts);
  const c=document.querySelector(`#patternPoints circle[data-point="${n}"]`);
  if(c)c.classList.add("active");
  document.getElementById("patternStatus").textContent=patternNow.length+" نقاط";
}
function startPattern(e){
  if(e.target.closest("text"))return;
  patternDrawing=true;
  document.getElementById("patternSvg").setPointerCapture(e.pointerId);
  addPatternPoint(pointFromEvent(e));
}
function movePattern(e){if(patternDrawing)addPatternPoint(pointFromEvent(e));}
function stopPattern(){patternDrawing=false;}
function openPattern(title,help){
  document.getElementById("patternTitle").textContent=title;
  document.getElementById("patternHelp").textContent=help;
  resetPattern();
  document.getElementById("patternOverlay").style.display="flex";
}
function closePattern(){
  document.getElementById("patternOverlay").style.display="none";
  pendingDeleteId=null;pendingPatternValue=null;patternStage="";
  resetPattern();
}
function deleteCustomer(id){
  if(!getSavedPattern()){
    alert("اضبط نمط الحماية أولاً من الإعدادات");
    showPage("settings");return;
  }
  pendingDeleteId=id;patternMode="delete";
  openPattern("🔐 تأكيد حذف الزبون","ارسم نمط الحماية بالسحب على النقاط");
}
function beginPatternChange(){
  if(getSavedPattern()){
    patternMode="change-old";patternStage="old";
    openPattern("التحقق من النمط القديم","ارسم النمط الحالي أولاً");
  }else{
    patternMode="setup";patternStage="new1";
    openPattern("إنشاء نمط جديد","ارسم نمطك الجديد بأربع نقاط أو أكثر");
  }
}
function finishPattern(){
  const drawn=patternNow.slice();
  if(drawn.length<4){alert("ارسم أربع نقاط على الأقل");return;}
  if(patternMode==="delete"){
    const saved=getSavedPattern();
    if(JSON.stringify(drawn)!==JSON.stringify(saved)){
      alert("النمط غير صحيح");resetPattern();return;
    }
    const id=pendingDeleteId;closePattern();
    if(!confirm("هل تريد حذف الزبون نهائياً؟"))return;
    customers=customers.filter(c=>c.id!==id);
    if(persist())renderCustomers();
    return;
  }
  if(patternMode==="change-old"){
    if(JSON.stringify(drawn)!==JSON.stringify(getSavedPattern())){
      alert("النمط القديم غير صحيح");resetPattern();return;
    }
    patternMode="change-new";patternStage="new1";
    openPattern("ارسم النمط الجديد","اختر نمطاً جديداً من أربع نقاط أو أكثر");return;
  }
  if(patternStage==="new1"){
    patternFirst=drawn;patternStage="new2";
    openPattern("تأكيد النمط الجديد","أعد رسم النمط نفسه للتأكيد");return;
  }
  if(patternStage==="new2"){
    if(JSON.stringify(drawn)!==JSON.stringify(patternFirst)){
      alert("الرسم غير متطابق، حاول مرة أخرى");patternStage="new1";patternFirst=[];
      openPattern("إعادة ضبط النمط","ارسم النمط الجديد مرة أخرى");return;
    }
    localStorage.setItem(patternKey,JSON.stringify(drawn));
    closePattern();
    alert("تم حفظ نمط الحماية بنجاح");
    showPage("settings");
  }
}
function renderThemeChoices(){
  const themes=[
    ["gold","ذهبي","#c9b18a"],["red","أحمر","#8d3535"],["green","أخضر","#315d49"],
    ["blue","أزرق","#34577e"],["purple","بنفسجي","#59446f"],["black","رمادي داكن","#252525"],
    ["orange","برتقالي","#92501f"],["pink","وردي","#884d69"],["teal","فيروزي","#286a70"],
    ["navy","كحلي","#263d61"],["brown","بني","#62452f"]
  ];
  const box=document.getElementById("themeChoices");box.innerHTML="";
  themes.forEach(([id,name,color])=>{
    const b=document.createElement("button");b.className="theme-choice";
    b.innerHTML=`<span class="theme-swatch" style="background:${color}"></span>${name}`;
    b.onclick=()=>{localStorage.setItem(themeKey,id);applyTheme();};
    box.append(b);
  });
  document.getElementById("settingsPatternStatus").textContent=getSavedPattern()?"نمط الحماية مضبوط ✓":"لم يتم ضبط نمط حماية بعد";
}
function applyTheme(){
  const t=localStorage.getItem(themeKey)||"gold";
  document.body.dataset.theme=t;
}
document.getElementById("patternSvg").addEventListener("pointerdown",startPattern);
document.getElementById("patternSvg").addEventListener("pointermove",movePattern);
document.getElementById("patternSvg").addEventListener("pointerup",stopPattern);
document.getElementById("patternSvg").addEventListener("pointercancel",stopPattern);
makePatternGrid();
applyTheme();
''' + s[end:]

p.write_text(s,encoding="utf-8")
print("تم تجهيز التحديث")
