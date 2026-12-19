'use strict';
(()=>{
const field=document.querySelector('[data-search]');if(!field)return;
const norm=s=>s.toLowerCase().replaceAll('ё','е').replace(/[^а-яa-z0-9]+/g,' ').trim(),sel=document.querySelector('#section');
const cards=[...document.querySelectorAll('.entry')].map(n=>[n,norm(n.textContent+' '+(n.dataset.key||''))]);
function run(){
 let w=norm(field.value).split(' ').map(x=>({кизы:'киз',кизов:'киз',дс:'деклар',вб:'wb',озон:'ozon',сгр:'сгр'}[x]||x)),count=0;
 for(const [n,t] of cards){
 n.hidden=!!((sel&&sel.value&&n.dataset.section!==sel.value)||!w.every(k=>t.includes(k)));if(!n.hidden)count++;
 }
 for(const group of document.querySelectorAll('.chapter'))group.hidden=!group.querySelector('.entry:not([hidden])');
 document.querySelector('#found').textContent=count?'Найдено — '+count:'Попробуйте часть слова или другую категорию.';
}
field.addEventListener('input',run);if(sel)sel.onchange=run;run()
})();
