'use strict';
(()=>{
const $=id=>document.getElementById(id),form=$('estimate'),services=JSON.parse(form.dataset.services),params=new URLSearchParams(location.search),ref=params.get('partner')||'';
const partner=/^[a-zA-Z0-9_-]{1,40}$/.test(ref)?ref:'',rub=v=>v.toLocaleString('ru-RU')+' ₽';
const fee=n=>n===0?0:n<=100?1200:n*(n<500?12:n<5000?7:n<10000?5:4);
function update(){
 const [label,rate]=services[$('documentType')?.value||0], n=$('amount')?$('amount').valueAsNumber:0, k=rate?$('quantity').valueAsNumber:1;
 if($('quantity'))$('quantity').disabled=!rate;
 const ok=Number.isInteger(n)&&n>=0&&n<=100000000&&Number.isInteger(k)&&k>0&&k<=999;
 const charge=fee(n),total=rate*k+charge;
 $('actions').hidden=!ok||!total;
 if(!ok||!total){$('breakdown').textContent='';$('total').textContent=ok?'Укажите объём':'Проверьте количество';return}
 let lines=[];
 if(rate)lines.push(label+' × '+k+' — от '+rub(rate*k));
 if(n)lines.push('Выпуск '+n+' КИЗ — '+rub(charge)+(n>100?' по '+charge/n+' ₽/шт.':' за партию'));
 $('total').textContent=(rate?'от ':'≈ ')+rub(total);
 $('breakdown').textContent=lines.join(' • ');
 const txt=['Здравствуйте! Уточните сроки и итоговую стоимость.',...lines,'Ориентир '+$('total').textContent,partner?'Партнёр '+partner:'CertGuide',form.dataset.contact].join('\n');
 $('letter').href='mailto:info@garantiso.ru?subject='+encodeURIComponent('Расчёт CertGuide')+'&body='+encodeURIComponent(txt);
 $('telegram').href='https://t.me/Progarantiso?text='+encodeURIComponent(txt);
}
form.addEventListener('input',update);form.addEventListener('submit',e=>e.preventDefault());update()
})();
