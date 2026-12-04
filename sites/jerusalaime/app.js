(function(){
var $=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
function toast(m){var t=document.getElementById('toast');if(!t)return;t.textContent=m;t.classList.add('on');setTimeout(function(){t.classList.remove('on')},1800)}
$('[data-copy]').forEach(function(b){b.onclick=function(){var u=b.dataset.copy;(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){toast('Lien copié')},function(){var i=document.createElement('input');i.value=u;document.body.appendChild(i);i.select();try{document.execCommand('copy');toast('Lien copié')}catch(e){toast('Copie impossible')}i.remove()})}});
var grid=document.getElementById('grid');
if(grid){var cats=$('.filters button'),state={f:'',t:''};
function apply(){var n=0;$('.card',grid).forEach(function(c){var ok=(!state.f||c.dataset.g===state.f)&&(!state.t||(' '+c.dataset.tags+' ').indexOf(' '+state.t+' ')>-1);c.style.display=ok?'':'none';if(ok)n++});
cats.forEach(function(b){b.classList.toggle('on',b.dataset.f===state.f)});$('.tagbar a').forEach(function(a){a.classList.toggle('on',a.dataset.tag===state.t)});
var c=document.getElementById('count');if(c)c.textContent=n+' billet'+(n>1?'s':'')+(state.t?' pour #'+state.t:'')}
function fromHash(){var m=location.hash.match(/tag=([^&]+)/);state.t=m?decodeURIComponent(m[1]):'';apply();if(m){var g=document.getElementById('billets');if(g)g.scrollIntoView()}}
cats.forEach(function(b){b.onclick=function(){state.f=b.dataset.f;apply()}});
$('.tagbar a').forEach(function(a){a.onclick=function(e){e.preventDefault();state.t=state.t===a.dataset.tag?'':a.dataset.tag;history.replaceState(null,'',state.t?'#tag='+state.t:'#billets');apply()}});
window.addEventListener('hashchange',fromHash);fromHash()}
var cs=document.querySelector('.comments');
if(cs){var k='jlm-c-'+cs.dataset.page,l=document.getElementById('clist'),f=document.getElementById('cform');
function get(){try{return JSON.parse(localStorage.getItem(k)||'[]')}catch(e){return[]}}
function draw(){l.innerHTML='';get().forEach(function(x){var li=document.createElement('li'),s=document.createElement('strong'),p=document.createElement('p');s.textContent=x.n;p.textContent=x.c;li.appendChild(s);li.appendChild(p);l.appendChild(li)})}
f.onsubmit=function(e){e.preventDefault();var a=get();a.push({n:f.n.value.trim(),c:f.c.value.trim()});try{localStorage.setItem(k,JSON.stringify(a))}catch(x){}f.reset();draw();toast('Commentaire ajouté (démo locale)')};draw()}
})();
