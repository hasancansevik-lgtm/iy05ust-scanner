const defaults={prob:85,sample:30,limit:5,odds:1.30};
const get=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))??d}catch{return d}};
let settings=get("scannerSettings",defaults), history=get("scannerHistory",[]);
const $=id=>document.getElementById(id);
function render(){
  $("prob").value=settings.prob;$("sample").value=settings.sample;$("limit").value=settings.limit;$("odds").value=settings.odds;
  $("dailyLimitView").textContent=settings.limit;$("countView").textContent=`${history.length} / 100`;
  const settled=history.filter(x=>x.result==="win"||x.result==="loss");
  $("rateView").textContent=settled.length?`${Math.round(settled.filter(x=>x.result==="win").length/settled.length*100)}%`:"—";
  $("historyCount").textContent=`${history.length} kayıt`;
  $("historyList").textContent=history.length?"Kayıtlar yüklendi.":"Henüz kayıt yok.";
}
document.querySelectorAll(".tab").forEach(btn=>btn.addEventListener("click",()=>{
 document.querySelectorAll(".tab,.panel").forEach(x=>x.classList.remove("active"));
 btn.classList.add("active");$(btn.dataset.tab).classList.add("active");
}));
$("saveSettings").addEventListener("click",()=>{
 const next={prob:+$("prob").value,sample:+$("sample").value,limit:+$("limit").value,odds:+$("odds").value};
 if(next.prob<50||next.prob>99||next.sample<5||next.sample>100||next.limit<1||next.limit>20||next.odds<1||!Object.values(next).every(Number.isFinite)){
  $("saveMsg").textContent="Lütfen geçerli değerler gir.";return;
 }
 settings=next;localStorage.setItem("scannerSettings",JSON.stringify(settings));$("saveMsg").textContent="Ayarlar bu cihaza kaydedildi.";render();
});
$("clearHistory").addEventListener("click",()=>{
 if(confirm("Bu cihazdaki tahmin geçmişi silinsin mi?")){history=[];localStorage.setItem("scannerHistory","[]");render();}
});
render();
if("serviceWorker" in navigator) window.addEventListener("load",()=>navigator.serviceWorker.register("./sw.js").catch(()=>{}));