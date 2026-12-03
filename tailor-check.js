
const storageKey = "AnasTailorCustomers";
const measurements = [
  ["sleeveWidth","وسع الكم"],
  ["sleeveLength","طول الكم"],
  ["shoulders","عرض الأكتاف"],
  ["garmentWidth","وسع الجلبية"],
  ["garmentLength","طول الجلبية"],
  ["robeLength","طول الجبة"],
  ["stoneLength","طول الحجر"]
];
let customers = [];
let editingId = null;
let pendingDeleteId = null;
let enteredPattern = [];
let currentListMode = "customers";

try {
  customers = JSON.parse(localStorage.getItem(storageKey) || "[]");
  if(!Array.isArray(customers)) customers = [];
} catch(e) { customers = []; }

function persist(){
  try {
    localStorage.setItem(storageKey,JSON.stringify(customers));
    return true;
  } catch(e) {
    alert("تعذر حفظ البيانات في المتصفح. افتح الموقع في Chrome العادي وليس التصفح الخفي، وتأكد أن مساحة الهاتف متاحة.\n\nالسبب: " + e.message);
    return false;
  }
}
function toggleSearch(){
  document.getElementById("searchArea").classList.toggle("show");
  document.getElementById("searchInput").focus();
}
function showPage(page){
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

function buildFields(){
  const identity=document.getElementById("identityFields");
  const container=document.getElementById("fields");
  identity.innerHTML="";
  container.innerHTML="";

  const identityItems=[
    ["number","رقم الزبون","number"],
    ["name","الاسم الكامل","text"]
  ];

  function addField(parent,id,label,type){
    const box=document.createElement("div");
    box.className="field"+(id==="name"?" name":"");
    const lab=document.createElement("label");
    lab.textContent=label;
    const input=document.createElement("input");
    input.id="f_"+id;
    input.type=type;
    input.placeholder=id==="number"?"تلقائي":label;
    if(type==="number"){
      input.inputMode="decimal";
      input.min="0";
    }
    if(id==="number") input.readOnly=true;
    box.append(lab,input);
    parent.append(box);
  }

  identityItems.forEach(([id,label,type])=>{
    addField(identity,id,label,type);
  });

  measurements.forEach(([id,label])=>{
    addField(container,id,label,"number");
  });
}
function nextNumber(){
  return String(Math.max(0,...customers.map(c=>Number(c.number)||0))+1).padStart(3,"0");
}
function newCustomer(){
  editingId=null;
  buildFields();
  document.getElementById("formTitle").textContent="تسجيل زبون جديد";
  document.getElementById("f_number").value=nextNumber();
  document.getElementById("extras").value="";
  document.getElementById("total").value="";
  document.getElementById("paid").value="";
  document.getElementById("balance").value="";
  document.getElementById("favorite").checked=false;
  showPage("form");
}
function updateBalance(){
  const total=Number(document.getElementById("total").value)||0;
  const paid=Number(document.getElementById("paid").value)||0;
  document.getElementById("balance").value=Math.max(0,total-paid);
}
function saveCustomer(){
  const number=document.getElementById("f_number").value;
  const name=document.getElementById("f_name").value.trim();
  if(!name){alert("اكتب اسم الزبون الأول");return;}
  const data={
    id:editingId||Date.now(),
    number,name,
    measurements:{},
    extras:document.getElementById("extras").value.trim(),
    total:Number(document.getElementById("total").value)||0,
    paid:Number(document.getElementById("paid").value)||0,
    favorite:document.getElementById("favorite").checked
  };
  measurements.forEach(([id])=>{
    data.measurements[id]=document.getElementById("f_"+id).value;
  });
  data.balance=Math.max(0,data.total-data.paid);
  if(editingId){
    const index=customers.findIndex(c=>c.id===editingId);
    if(index>=0) customers[index]=data;
  }else customers.push(data);
  if(!persist()) return;
  alert("تم حفظ بيانات الزبون بنجاح");
  showPage("customers");
}
function editCustomer(id){
  const c=customers.find(x=>x.id===id);
  if(!c)return;
  editingId=id;
  buildFields();
  document.getElementById("formTitle").textContent="تعديل بيانات الزبون";
  document.getElementById("f_number").value=c.number;
  document.getElementById("f_name").value=c.name;
  measurements.forEach(([key])=>{
    document.getElementById("f_"+key).value=c.measurements?.[key]||"";
  });
  document.getElementById("extras").value=c.extras||"";
  document.getElementById("total").value=c.total||"";
  document.getElementById("paid").value=c.paid||"";
  document.getElementById("balance").value=c.balance||0;
  document.getElementById("favorite").checked=!!c.favorite;
  showPage("form");
}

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
    const x=50+((i-1)%3)*100;
    const y=50+Math.floor((i-1)/3)*100;
    const c=document.createElementNS("http://www.w3.org/2000/svg","circle");
    c.setAttribute("cx",x);
    c.setAttribute("cy",y);
    c.setAttribute("r",13);
    c.dataset.point=i;
    g.append(c);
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
  const saved=getSavedPattern();
  if(saved){
    patternMode="change-old";
    patternStage="old";
    patternFirst=[];
    openPattern("تعديل رمز الحماية","ارسم رمز الحماية القديم أولاً");
  }else{
    patternMode="setup";
    patternStage="new1";
    patternFirst=[];
    openPattern("إنشاء رمز الحماية","ارسم الرمز الجديد باستخدام أربع نقاط أو أكثر");
  }
}
function patternMatches(drawn,saved){
  if(!Array.isArray(saved) || drawn.length!==saved.length) return false;
  const same=drawn.every((v,i)=>v===saved[i]);
  const reverse=drawn.every((v,i)=>v===saved[saved.length-1-i]);
  return same || reverse;
}
function finishPattern(){
  const drawn=patternNow.slice();
  if(drawn.length<4){alert("ارسم أربع نقاط على الأقل");return;}
  if(patternMode==="delete"){
    const saved=getSavedPattern();
    if(!patternMatches(drawn,saved)){
      alert("النمط غير صحيح");resetPattern();return;
    }
    const id=pendingDeleteId;closePattern();
    if(!confirm("هل تريد حذف الزبون نهائياً؟"))return;
    customers=customers.filter(c=>c.id!==id);
    if(persist())renderCustomers();
    return;
  }
  if(patternMode==="change-old"){
    if(!patternMatches(drawn,getSavedPattern())){
      alert("النمط القديم غير صحيح");resetPattern();return;
    }
    patternMode="change-new";patternStage="new1";
    openPattern("اكتب الرمز الجديد","ارسم رمزاً جديداً من أربع نقاط أو أكثر");return;
  }
  if(patternStage==="new1"){
    patternFirst=drawn;patternStage="new2";
    openPattern("تأكيد الرمز الجديد","أعد رسم الرمز نفسه للتأكيد");return;
  }
  if(patternStage==="new2"){
    if(JSON.stringify(drawn)!==JSON.stringify(patternFirst)){
      alert("الرسم غير متطابق، حاول مرة أخرى");patternStage="new1";patternFirst=[];
      openPattern("اكتب الرمز الجديد","الرسم غير متطابق، حاول مرة أخرى");return;
    }
    localStorage.setItem(patternKey,JSON.stringify(drawn));
    closePattern();
    alert("تم حفظ نمط الحماية بنجاح");
    showPage("settings");
  }
}
function renderThemeChoices(){
  const themes=[
    ["black","أسود وسماوي","#05070d"],
    ["white","أبيض وأزرق","#ffffff"],
    ["gold","ذهبي فاخر","#302515"],
    ["red","أحمر فاقع","#ff3b5c"],
    ["green","أخضر زمردي","#064e3b"],
    ["blue","أزرق سماوي","#0b2f6b"],
    ["purple","بنفسجي فاقع","#3b0764"],
    ["orange","برتقالي","#7c2d12"],
    ["pink","وردي فاقع","#831843"],
    ["teal","فيروزي","#134e4a"],
    ["navy","كحلي","#0b1f45"],
    ["brown","بني ذهبي","#422006"]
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

function renderCustomers(){
  const list=document.getElementById("customerList");
  const query=(document.getElementById("searchInput").value||"").trim().toLowerCase();
  const filtered=customers.filter(c=>{
    const matchesSearch=c.name.toLowerCase().includes(query)||String(c.number).includes(query);
    const matchesMode=currentListMode==="favorites"?!!c.favorite:true;
    return matchesSearch && matchesMode;
  });
  document.querySelector("#customersPage h2").textContent=
    currentListMode==="favorites"?"⭐ الزبائن المميزون":"دفتر الزبائن";
  document.getElementById("count").textContent=
    (currentListMode==="favorites"?"عدد المميزين: ":"عدد الزبائن: ")+filtered.length;
  list.innerHTML="";
  if(!filtered.length){
    list.innerHTML='<div class="panel empty">لا يوجد زبائن في هذا القسم</div>';
    return;
  }
  filtered.forEach(c=>{
    const card=document.createElement("div");
    card.className="customer";
    const head=document.createElement("div");
    head.className="customerhead";
    const title=document.createElement("strong");
    title.textContent=(c.favorite?"⭐ ":"")+c.number+" — "+c.name;
    const status=document.createElement("span");
    status.className="status";
    status.textContent=c.balance>0?"متبقي "+c.balance+" ج":"الحساب مدفوع";
    head.append(title,status);
    card.append(head);
    const row=document.createElement("div");
    row.className="horizontal";
    const cells=[
      ["الإجمالي",c.total],["المدفوع",c.paid],["المتبقي",c.balance],
      ...measurements.map(([key,label])=>[label,c.measurements?.[key]||"—"])
    ];
    cells.forEach(([label,value])=>{
      const cell=document.createElement("div");
      cell.className="cell";
      const lab=document.createElement("label");lab.textContent=label;
      const val=document.createElement("strong");val.textContent=value||"—";
      cell.append(lab,val);row.append(cell);
    });
    card.append(row);
    if(c.extras){
      const extra=document.createElement("div");
      extra.className="small";
      extra.textContent="الإضافات: "+c.extras;
      card.append(extra);
    }
    const actions=document.createElement("div");
    actions.className="actions";
    const edit=document.createElement("button");edit.textContent="تعديل / طلب جديد";edit.className="primary";edit.onclick=()=>editCustomer(c.id);
    const del=document.createElement("button");del.textContent="حذف";del.className="danger";del.onclick=()=>deleteCustomer(c.id);
    actions.append(edit,del);card.append(actions);
    list.append(card);
  });
}
buildFields();
renderCustomers();
