(function(){
var $=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
function toast(m){var t=document.getElementById('toast');if(!t)return;t.textContent=m;t.classList.add('on');setTimeout(function(){t.classList.remove('on')},1800)}
$('[data-copy]').forEach(function(b){b.onclick=function(){var u=b.dataset.copy,ok=b.dataset.ok||'OK';(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){toast(ok)},function(){var i=document.createElement('input');i.value=u;document.body.appendChild(i);i.select();try{document.execCommand('copy');toast(ok)}catch(e){}i.remove()})}});
var grid=document.getElementById('grid');
if(grid){var st={z:'',g:'',t:''},btns=$('.filters button');
function apply(){var n=0;$('.card',grid).forEach(function(c){var ok=(!st.z||c.dataset.z===st.z)&&(!st.g||c.dataset.g===st.g)&&(!st.t||(' '+c.dataset.tags+' ').indexOf(' '+st.t+' ')>-1);c.style.display=ok?'':'none';if(ok)n++});
btns.forEach(function(b){b.classList.toggle('on',b.dataset.f===st[b.dataset.k])});$('.tagbar a').forEach(function(a){a.classList.toggle('on',a.dataset.tag===st.t)});
var c=document.getElementById('count');if(c)c.textContent=n+' '+(n>1?c.dataset.many:c.dataset.one)+(st.t?' '+c.dataset.for+' #'+st.t:'')}
function fromHash(){var m=location.hash.match(/tag=([^&]+)/);st.t=m?decodeURIComponent(m[1]):'';apply();if(m){var g=document.getElementById('billets');if(g)g.scrollIntoView()}}
btns.forEach(function(b){b.onclick=function(){st[b.dataset.k]=b.dataset.f;apply()}});
$('.tagbar a').forEach(function(a){a.onclick=function(e){e.preventDefault();st.t=st.t===a.dataset.tag?'':a.dataset.tag;history.replaceState(null,'',st.t?'#tag='+st.t:'#billets');apply()}});
window.addEventListener('hashchange',fromHash);fromHash()}
var cs=document.querySelector('.comments');
if(cs){var cfg=window.JLM_GISCUS,slot=document.getElementById('giscus-slot');
if(cfg&&slot){var s=document.createElement('script');s.src='https://giscus.app/client.js';s.async=true;s.crossOrigin='anonymous';
var at={'data-repo':cfg.repo,'data-repo-id':cfg.repoId,'data-category':cfg.category,'data-category-id':cfg.categoryId,'data-mapping':'pathname','data-reactions-enabled':'1','data-input-position':'top','data-theme':'light','data-lang':document.documentElement.lang||'fr'};
Object.keys(at).forEach(function(k){s.setAttribute(k,at[k])});slot.appendChild(s)}
var k='jlm-c-'+cs.dataset.page,l=document.getElementById('clist'),f=document.getElementById('cform');
function get(){try{return JSON.parse(localStorage.getItem(k)||'[]')}catch(e){return[]}}
function draw(){l.innerHTML='';get().forEach(function(x){var li=document.createElement('li'),s=document.createElement('strong'),p=document.createElement('p');s.textContent=x.n;p.textContent=x.c;li.appendChild(s);li.appendChild(p);l.appendChild(li)})}
f.onsubmit=function(e){e.preventDefault();var a=get();a.push({n:f.n.value.trim(),c:f.c.value.trim()});try{localStorage.setItem(k,JSON.stringify(a))}catch(x){}f.reset();draw();toast(f.dataset.ok)};draw()}
})();
