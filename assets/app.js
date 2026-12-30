(function(){
var t=document.createElement('div');t.id='tip';document.body.appendChild(t);
document.querySelectorAll('[data-tip]').forEach(function(e){
 function show(x,y){t.innerHTML='';e.dataset.tip.split('｜').forEach(function(s){var d=document.createElement('div');d.textContent=s;t.appendChild(d)});t.style.display='block';t.style.left=Math.max(8,Math.min(x+14,innerWidth-t.offsetWidth-8))+'px';t.style.top=Math.max(8,Math.min(y+14,innerHeight-t.offsetHeight-8))+'px'}
 e.addEventListener('mousemove',function(v){show(v.clientX,v.clientY)});e.addEventListener('mouseleave',function(){t.style.display='none'});
 e.addEventListener('focus',function(){var r=e.getBoundingClientRect();show(r.left+200,r.bottom)});e.addEventListener('blur',function(){t.style.display='none'})});
var tb=document.getElementById('cmp');
if(tb){var f='全部',cn=document.getElementById('cn');
 var ap=function(){var n=0;tb.querySelectorAll('tbody tr').forEach(function(r){var ok=(f==='全部'||r.dataset.t===f)&&(!cn.checked||r.dataset.o==='国产');r.hidden=!ok;if(ok)n++});document.getElementById('cnt').textContent=n?'共 '+n+' 个型号':'没有符合条件的型号'};
 document.querySelectorAll('[data-f]').forEach(function(b){b.onclick=function(){f=b.dataset.f;document.querySelectorAll('[data-f]').forEach(function(o){o.setAttribute('aria-pressed',o===b)});ap()}});cn.onchange=ap;ap()}
var out=document.getElementById('out');
if(out){var ids=['d1','f1','d2','mod','inj','cyc','hrs','bat','pc','ps'];
 var go=function(){var v={},bad=false;ids.forEach(function(i){v[i]=parseFloat(document.getElementById(i).value);if(!(v[i]>=0))bad=true});
 if(bad||!v.d1||!v.f1||!v.inj||!v.cyc||!v.hrs||!v.bat||v.mod>=100){out.textContent='请填写大于 0 的数值，改性剂比例需小于 100%。';return}
 var F=v.f1*Math.pow(v.d2/v.d1,2),m=v.mod/100,co=F*(1-m)*.9*60/1000,so=F*m*60/1000,day=v.inj*60/v.cyc*v.hrs,h=v.bat/v.inj*v.cyc/60;
 var cost=(co*v.pc+so*v.ps)*h/v.bat;
 var k=F<=20?'分析/半制备，20 mL/min 级':F<=50?'半制备，50 mL/min 级':F<=150?'制备，150 mL/min 级':F<=250?'制备，200–250 mL/min 级':F<=350?'大制备，350 mL/min 级':F<=660?'大制备，600 mL/min 级':'工业级，1000 mL/min 以上';
 var g=function(x){return x>=100?Math.round(x).toLocaleString('zh-CN'):x>=10?x.toFixed(1):x.toFixed(2)};
 var a=[['放大后总流量',g(F)+' mL/min'],['建议设备档位',k],['日处理量',day>=1000?g(day/1000)+' kg/天':g(day)+' g/天'],['完成该批次',g(h)+' 小时，约 '+Math.ceil(h/v.hrs)+' 个工作日'],['CO2 用量',g(co)+' kg/h，整批 '+g(co*h)+' kg'],['改性剂用量',g(so)+' L/h，整批 '+g(so*h)+' L'],['流动相成本',g(cost)+' 元/g（不含柱、人工、折旧）']];
 out.innerHTML='<dl class="kv">'+a.map(function(r){return '<div><dt>'+r[0]+'</dt><dd>'+r[1]+'</dd></div>'}).join('')+'</dl>'};
 ids.forEach(function(i){document.getElementById(i).addEventListener('input',go)});go()}
})();
