'use strict';
(async()=>{
 const el=id=>document.getElementById(id),params=new URLSearchParams(location.search),pick=el('pick'),task=el('task'),qty=el('qty');
 const norm=t=>t.toLowerCase().replaceAll('ё','е').trim();
 try{
 const [rows,tasks]=await Promise.all(['api/v1/products.json','tasks.json'].map(u=>fetch(u).then(r=>r.json())));
 if(Object.hasOwn(tasks,params.get('task')))task.value=params.get('task');
 function update(){
 const d=rows.find(x=>x.id===pick.value);
 el('result').hidden=!d;
 el('status').textContent=d?'Найдено — '+pick.options.length:'Совпадений нет. Попробуйте часть названия или обратитесь к менеджеру.';
 if(!d)return;
 const [title,lead,action]=tasks[task.value];
 el('name').textContent=d.name;
 el('review').textContent=d.review;
 el('focus').textContent='Уточните '+d.focus+'. Для проверки нужны сведения по пунктам — '+d.fields.join(', ')+'.';
 el('request').textContent=d.supplier_request;
 el('advice').textContent=lead+' '+action;
 el('how').href=task.value+'.html';
 el('more').href=d.url;
 el('price').href='./?product='+d.id+'#calc';
 const msg=['Здравствуйте! Прошу проверить товар «'+d.name+'».',title,qty.value&&qty.validity.valid?'Партия — '+qty.value+' шт.':'','Уточните требования, стоимость и сроки.',d.url].filter(Boolean).join('\n');
 el('draft').value=msg;
 el('email').href='mailto:info@garantiso.ru?subject='+encodeURIComponent(d.name)+'&body='+encodeURIComponent(msg);
 el('tg').href='https://t.me/Progarantiso?text='+encodeURIComponent(msg);
 if(!qty.validity.valid)el('status').textContent='Некорректный объём исключён из заявки. Укажите целое число от 1 до 100 000 000.';
 }
 function filter(){
 const words=norm(el('term').value).split(/\s+/).map(x=>x.length>5?x.replace(/(ами|ов|ая|ые|и|ы|а|у)$/,''):x);
 pick.replaceChildren(...rows.filter(d=>words.every(w=>norm(d.name+' '+d.category).includes(w))).map(d=>new Option(d.name,d.id)));
 update();
 }
 filter();
 if(rows.some(d=>d.id===params.get('product')))pick.value=params.get('product');
 el('term').oninput=filter;pick.onchange=task.onchange=qty.oninput=update;update();
 }catch{el('status').textContent='Не удалось загрузить данные. Откройте раздел «1 000 товаров» или позвоните 8 800 700-22-56.'}
})();
