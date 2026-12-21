"""Build the public, read-only CertGuide library using only the Python standard library."""
from pathlib import Path
from html import escape as e
import json, re, shutil, itertools, collections, xml.etree.ElementTree as ET
BASE='https://sodey101-blip.github.io/CertGuide/'
OUT=Path('_site')
OUT.mkdir(exist_ok=True)
def write(file,body):
 p=OUT/file;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(body,encoding='utf8')
def dump(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def read(file):return Path(file).read_text(encoding='utf8')
def get(file):return json.loads(read(file))
def api(file,d):write('api/v1/'+file+'.json',dump(d))
def ld(d):return '<script type="application/ld+json">'+dump({'@context':'https://schema.org',**d}).replace('<',r'\u003c')+'</script>'
def titlecase(t):return t[0].upper()+t[1:]
for f in Path('.').iterdir():
 if f.is_file() and f.suffix in ('.html','.css','.js','.md','.json','.xml') and f.name not in ('sources.json','questions.json'):
  shutil.copyfile(f,OUT/f.name)
contact='Гарантия Качества · Бесплатно по РФ 8 800 700-22-56 · info@garantiso.ru · https://garantiso.ru/ · Дежурный менеджер https://t.me/Progarantiso'
org={'@type':'Organization','@id':BASE+'#organization','name':'ООО «Гарантия Качества»','url':'https://garantiso.ru/','telephone':'+78007002256','email':'info@garantiso.ru','sameAs':['https://t.me/Progarantiso']}
contacts='<a href="tel:+78007002256">8 800 700-22-56 · бесплатно по РФ</a><a href="mailto:info@garantiso.ru">info@garantiso.ru</a><a href="https://garantiso.ru/">garantiso.ru</a><a href="https://t.me/Progarantiso">Дежурный менеджер @Progarantiso</a>'
sections=[('check.html','Проверить товар'),('groups.html','50 групп'),('products.html','1 000 товаров'),('faq.html','300 ответов'),('api.html','API и данные'),('widgets.html','Виджеты')]
nav=''.join(f'<a href="{k}">{s}</a>' for k,s in sections)
pages=[]
def page(path,title,desc,body,schema=None,script='',widget=False):
 url=BASE+path; pages.append(url)
 header='<header><div class="wrap"><a class="brand" href="./">✓ CertGuide</a><nav><a href="./#calc">Калькулятор</a>'+nav+'</nav></div></header>'
 footer='<footer><div class="wrap"><b>Гарантия Качества</b>'+contacts+'</div></footer>'
 data=ld({'@graph':[org,schema or {'@type':'WebPage','url':url,'name':title,'publisher':{'@id':org['@id']}}]})
 content=body if widget else header+'<main>'+body+'</main>'+footer
 write(path,f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)} · CertGuide</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}"><link rel="stylesheet" href="library.css">{data}</head><body'+(' class="widget"' if widget else '')+'>'+content+(f'<script defer src="{script}"></script>' if script else '')+'</body></html>')
def finder(placeholder,groups):
 opts=''.join(f'<option value="{e(g)}">{e(g)}</option>' for g in groups)
 return f'<div class="grid"><input type="search" aria-label="Поиск" placeholder="{placeholder}" data-search><select aria-label="Раздел" id="section"><option value="">Все разделы</option>{opts}</select></div><p class="muted" id="found" aria-live="polite"></p>'
prices=[['Только маркировка',0],['Сертификат ТР ТС',19000],['Декларация ТР ТС',9000],['Добровольный сертификат',8500],['ISO 9001',9500],['ISO 14001',9500],['Пожарная декларация',12000],['Добровольный пожарный сертификат',19000],['Обязательный пожарный сертификат',25000]]
docurl='https://garantiso.ru/';markurl=docurl+'markirovka-chestnyj-znak/'
urlmap=get('sources.json')
def src(k):
 if k in urlmap:
  y={'025':2012,'032':2013,'037':2016,'043':2017}.get(k,2011)
  return {'title':('ТР ЕАЭС ' if y>=2016 else 'ТР ТС ')+k+'/'+str(y),'url':urlmap[k]}
 if k=='СГР':return {'title':'Единый перечень · решение КТС № 299','url':'https://docs.eaeunion.org/'}
 return {'title':'Правовые акты РФ · '+('пожарная безопасность, 123-ФЗ' if k=='ПБ' else 'постановление № 2425'),'url':'https://pravo.gov.ru/'}
links=lambda a:' · '.join(f'<a href="{s["url"]}">{e(s["title"])}</a>' for s in a)
qa=get('questions.json');assert len(qa)==len(set(x['question'] for x in qa))==300
categories={'Маркировка и КИЗ':'маркиров|киз|честн|gtin|дата матрикс|этикет|код на обув','Реестры и подпись':'подпис|подпись|реестр|аккредит|крипто|ключа|кабинет|госуслуг','Площадки и бренды':'бренд|wb|озон|ozon|маркетплейс|площадк|товарн.+знак|марк[иу] ','Образцы и испытания':'протокол|лаборат|испытан|образц|образе','Поставки и импорт':'кита|ввоз|карго|импорт|кырг|киргиз|тамож|тн вэд|постав|завод','Стоимость и сроки':'стоит|денег|цен[уыае]|оплат|срок|быстр|расч[её]т|плат[её]ж|смет|стоимост|скидк|времени','Письма и заключения':'отказн|письм|заключен','Оформление документов':'деклар|сертификат|заявител|документ|оформ|сгр','Другие вопросы':'.'}
buckets=collections.defaultdict(list)
for i,d in enumerate(qa,1):
 cat=next(k for k,rx in categories.items() if re.search(rx,d['question'].lower()))
 d.update(id='q%03d'%i,category=cat,url=BASE+'faq.html#q%03d'%i)
 buckets[cat].append(d)
def question(d):return {'@type':'Question','name':d['question'],'url':d['url'],'acceptedAnswer':{'@type':'Answer','text':d['answer']}}
def details(d):return f"""<details class="entry" data-section="{d['category']}" id="{d['id']}"><summary>{e(d['question'])}</summary><p>{e(d['answer'])}</p><a href="#{d['id']}">Ссылка на ответ</a> · <a href="./#calc">Рассчитать услугу</a></details>"""
faqbody='<small>Из обращений в «Гарантию Качества»</small><h1>300 вопросов клиентов</h1><p>Вопросы отредактированы и обезличены. Ответы подготовлены для справочника и помогают уточнить задачу перед консультацией. Для итогового решения нужно проверить характеристики товара и актуальную редакцию требований.</p>'+finder('Например, образцы или КИЗ',buckets)
for cat,ds in buckets.items():faqbody+='<section class="chapter"><h2>'+cat+'</h2>'+''.join(map(details,ds))+'</section>'
page('faq.html','300 вопросов о документах и маркировке','Ответы на вопросы клиентов о сертификатах, декларациях, КИЗ, испытаниях и продаже на маркетплейсах.',faqbody,{'@type':'FAQPage','url':BASE+'faq.html','mainEntity':list(map(question,qa))},'finder.js')
api('faq',qa)
checks=read('checks.txt').strip().splitlines()
groups=[];products=[];area=''
guides=[62,66,63,60,64,69,60,63,68,60,75,76,60,69,78,79,65,65,65,12,70,71,74,73,70,50,51,51,57,59,80,81,80,83,81,84,84,12,84,84,84,85,86,30,32,33,11,84,12,12]
for line in read('topics.txt').strip().splitlines():
 if '|' not in line:area=line;continue
 group,regs,factor,route,inputs,risk,items=line.split('|');n=len(groups);groups.append(group)
 names=items.split(';');facts=checks[n].split(';');assert len(facts)==len(names)==20,(group,len(facts))
 for j,name in enumerate(names):
  num=len(products)+1;key='p%04d'%num
  q=f'Какие документы проверить для товара «{name}»?'
  request=f'Готовим закупку позиции «{name}». Уточните, пожалуйста, {facts[j]}. Пришлите фото маркировки, точную модель и сведения по следующим пунктам: {inputs}. Отметьте отличия остальных вариантов от показанного образца.'
  data=dict(id=key,name=titlecase(name),category=group,section=area,focus=facts[j],criterion=factor,review=route,fields=inputs.split(', '),risk=risk,supplier_request=request,references=[src(k) for k in regs.split(',')],url=BASE+key+'.html',status='preliminary')
  products.append(data)
assert len(products)==len(set(d['name'] for d in products))==1000
api('products',products)
index='<small>50 товарных групп · 1 000 памяток</small><h1>Что проверить до заказа товара?</h1><p>Выберите товар по названию или по характеристике. Каждая памятка содержит вопрос изготовителю, набор исходных данных и направления проверки. Это редакционный справочник, а не реестр действующих документов.</p>'+finder('Например, боди, диффузор или привод',groups)
for cat,items in itertools.groupby(products,key=lambda p:p['category']):
 index+='<section class="chapter"><h2>'+cat+'</h2><div class="items">'
 for d in items:
  index+=f"""<a class="entry item" data-section="{cat}" data-key="{d['section']} {d['criterion']}" href="{d['id']}.html">{d['name']}<span>Уточните {d['focus']}</span></a>"""
 index+='</div></section>'
page('products.html','Документы на 1 000 товаров','Поиск по виду изделия, материалу и назначению. Вопросы поставщику и ориентиры для проверки требований РФ и ЕАЭС.',index,{'@type':'CollectionPage','name':'Товарный справочник','url':BASE+'products.html','mainEntity':{'@type':'ItemList','numberOfItems':1000,'itemListElement':[{'@type':'ListItem','position':i,'name':d['name'],'url':d['url']} for i,d in enumerate(products,1)]}},'finder.js')
routes=[
 ('market','Документы для Wildberries и Ozon','Сопоставьте артикул в карточке с моделью в приложении к документу. Если продаёте набор, перечислите компоненты отдельно.','Запросите у поставщика номер записи и приложения. Проверьте, на какую продукцию и фабрику они распространяются. Сохраните текст требования площадки.',[53,106,9,170,189]),
 ('import','Проверка товара перед импортом из Китая','До оплаты партии запросите данные фактического изготовителя и спецификацию каждой модели. Разделите торговую компанию и фабрику.','Сверьте маркировку образца с проектом инвойса. Уточните, кто заявитель и как передать образцы для испытаний. Согласуйте место нанесения кодов до отгрузки.',[150,168,245,141,26]),
 ('mark','Маркировка «Честный знак» и расчёт КИЗ','Соберите описание, ТН ВЭД, ОКПД2 и дату выпуска или ввоза. Сверьте их с правилами товарной группы. По одному названию решение принимать рискованно.','Разделите остатки и новую поставку. Уточните, какие единицы продаются отдельно, где уже нанесён Data Matrix и кто отвечает за ввод в оборот. Для расчёта укажите только нужный объём выпуска.',[154,171,118,47,127]),
 ('code','Как проверить код ТН ВЭД у поставщика','Попросите объяснить выбор кода через назначение, состав и принцип работы. Сравните с техническим описанием модели.','Если поставщики предложили разные варианты, составьте таблицу отличий. Отдельно укажите комплектность, материалы и способ использования. Передайте спорные позиции специалисту для проверки.',[120,219,171,189])]
def route_links():
 return '<div class="grid">'+''.join(f'<a class="entry item" href="{slug}.html">{title} ↗</a>' for slug,title,*_ in routes)+'</div>'
for slug,title,lead,step,nums in routes:
 content=f'<small>Памятка продавцу</small><h1>{title}</h1><p>{lead}</p><section class="panel tint"><h2>Следующий шаг</h2><p>{step}</p><a class="btn" href="check.html?task={slug}">Выбрать товар и собрать заявку</a></section>'
 if slug=='mark':
  content+='<h2>Стоимость выпуска кодов</h2><p>Примеры по тарифу компании. При 500 кодах по 7 ₽ получится 3 500 ₽, при 5 000 по 5 ₽ — 25 000 ₽. Печать и дополнительные операции уточняйте отдельно.</p><a href="widget-kiz.html">Рассчитать свой объём</a> · <a href="https://честныйзнак.рф/">Сверить правила системы</a>'
 content+='<h2>Вопросы клиентов</h2>'+''.join(f'<h3>{e(qa[i-1]["question"])}</h3><p>{e(qa[i-1]["answer"])}</p><a href="faq.html#q{i:03d}">Ответ в справочнике</a>' for i in nums)
 page(slug+'.html',title,lead,content+'<h2>Другие задачи</h2>'+route_links())
def family(d):return 'group-%02d.html'%((int(d['id'][1:])-1)//20+1)
directory=''
for cat,arr in itertools.groupby(products,key=lambda p:p['category']):
 rows=list(arr);first=rows[0];path=family(first)
 directory+=f'<a class="entry item" href="{path}">{cat}<span>{first["criterion"]}</span></a>'
 table=''.join(f'<tr><td><a href="{d["id"]}.html">{d["name"]}</a></td><td>{titlecase(d["focus"])}</td><td><a href="check.html?product={d["id"]}" aria-label="Проверить — {d["name"]}">Выбрать</a></td></tr>' for d in rows)
 content=f'<a href="groups.html">← Все группы</a><h1>{cat} — документы и проверка товара</h1><p>{first["review"]}</p><p>{first["risk"]}</p><div class="box"><b>Что сравнить у поставщиков</b><p>{", ".join(first["fields"]).capitalize()}.</p>{" · ".join("<a href="+e(x["url"])+">"+e(x["title"])+"</a>" for x in first["references"])}</div><h2>Сравнение 20 товаров</h2><table style="width:100%;text-align:left;font-size:clamp(13px,2vw,17px);overflow-wrap:anywhere;border-spacing:6px 13px"><thead><tr><th>Товар</th><th>Что уточнить</th><th>Заявка</th></tr></thead><tbody>{table}</tbody></table><h2>Дальше</h2>'+route_links()
 page(path,cat+' — сертификация и маркировка',first['review'],content,{'@type':'ItemList','name':cat,'url':BASE+path,'itemListElement':[{'@type':'ListItem','position':i,'name':d['name'],'url':d['url']} for i,d in enumerate(rows,1)]})
page('groups.html','Сертификация и маркировка по товарным группам','Сравните характеристики моделей, выберите документы и подготовьте запрос поставщику.','<small>1 000 товаров · 50 групп</small><h1>Какой товар вы продаёте?</h1><p>Выберите группу, чтобы сравнить 20 товаров и узнать, какие отличия важны при проверке документов.</p><div class="items">'+directory+'</div><h2>Задачи продавца</h2>'+route_links())
options=''.join(f'<option value="{slug}">{title}</option>' for slug,title,*_ in routes)
page('check.html','Проверить товар для WB и Ozon — документы и КИЗ','Получите список характеристик для проверки, запрос поставщику и предварительную заявку менеджеру.',f"""<small>Бесплатно · без регистрации</small><h1>Проверка товара перед поставкой</h1><p>Выберите товар и задачу. Сервис подготовит список для проверки и черновик обращения. Окончательный вывод сделает специалист по вашей модели.</p>
<section class="box"><div class="grid"><label>1. Найдите товар<input type="search" id="term" placeholder="Например, шампунь"></label><label>2. Выберите вариант<select id="pick"></select></label></div>
<div class="grid"><label>3. Что нужно проверить<select id="task">{options}</select></label><label>4. Объём партии, шт. (необязательно)<input type="number" min="1" max="100000000" id="qty" placeholder="500"></label></div><p id="status" role="status">Загружаем справочник…</p></section>
<section id="result" hidden><h2 id="name"></h2><p id="review"></p><p id="focus"></p><a id="more">Карточка и источники</a><section class="panel tint"><small>По вашей задаче</small><p id="advice"></p><a id="how">Подробная инструкция</a></section>
<h2>Запрос поставщику</h2><p id="request"></p><h2>Заявка на проверку</h2><textarea aria-label="Текст заявки" id="draft" readonly></textarea><p class="muted">Данные обрабатываются в браузере. Вы сами отправляете сообщение в выбранном приложении.</p><div class="buttons"><a class="btn" id="tg">Открыть Telegram</a><a id="email">Написать по почте</a><a id="price">Калькулятор стоимости</a></div></section><h2>Проверка по этапам</h2>"""+route_links(),script='check.js')
write('tasks.json',dump({s:[t,l,a] for s,t,l,a,_ in routes}))

# Manually chosen FAQ links per product family
choose=[155, 47, 163, 15, 287, 61, 223, 158, 72, 104, 71, 138, 15, 66, 144, 144, 23, 53, 49, 82, 64, 64, 276, 20, 59, 115, 224, 253, 178, 115, 176, 143, 68, 189, 228, 74, 74, 100, 228, 85, 128, 66, 218, 72, 224, 37, 213, 128, 266, 139]
def faq_for(d):
 return choose[(int(d['id'][1:])-1)//20]
for i,d in enumerate(products):
 name=d['name'];key=d['id'];label=name+' — документы и вопросы поставщику';focus=d['focus'];other=products[i//20*20+(i+1)%20];source=links(d['references'])
 faq=qa[faq_for(d)];d['related_question']=faq['id']
 api('products/'+key,d)
 related=''.join(f'<li><a href="{x["id"]}.html">{x["name"]}</a> — уточните {x["focus"]}.</li>' for x in [other,products[i//20*20+(i+19)%20]])
 lead=f'Для позиции «{name}» в первую очередь уточните {focus}.'
 body=f"""<a href="products.html">← Справочник товаров</a> · <a href="{family(d)}">{d['category']}</a>
 <h1>{name}</h1><p>{lead} При идентификации особенно важны следующие сведения: {d['criterion']}.</p>
 <div class="grid"><section class="box"><small>01 / С чего начать</small><h2>Проверка требований</h2><p>{d['review']}</p><p>{source}</p><p class="muted">Ссылки указывают, где начать проверку. Для вывода нужны актуальные перечни, исключения и описание конкретной модели.</p></section>
 <section class="box"><small>02 / Материалы для расчёта</small><h2>Что собрать</h2><ul>{''.join('<li>'+titlecase(x)+'</li>' for x in d['fields'])}<li>Маркировку и инструкцию производителя</li></ul><p>{d['risk']}</p></section></div>
 <section class="panel tint"><h2>Запрос поставщику</h2><p>{d['supplier_request']}</p><div class="buttons"><a class="btn" href="check.html?product={key}">Проверить товар и КИЗ</a><a href="./?product={key}#calc">Рассчитать стоимость</a><a href="https://t.me/Progarantiso">Обсудить с менеджером</a></div></section>
 <h2>Вопрос из практики</h2><p><b>{e(faq['question'])}</b></p><p>{e(faq['answer'])}</p><a href="{faq['url']}">Перейти к ответу в FAQ</a><h2>Сравните соседние позиции</h2><ul>{related}</ul><p class="muted">Памятка {key.upper()} · <a href="api/v1/products/{key}.json">Данные JSON</a> · <a href="catalog.html">Поиск по описаниям из выгрузок</a></p>"""
 page(key+'.html',label,lead+' '+d['review'],body,{'@type':'Article','headline':label,'description':lead,'url':d['url'],'mainEntityOfPage':d['url'],'about':{'@type':'Thing','name':name},'publisher':{'@id':org['@id']},'author':{'@id':org['@id']},'articleSection':d['category'],'citation':[x['url'] for x in d['references']]})
api('products',products)
# Integrate the existing public pages without changing their business logic.
old=[];articles=[]
for srcfile in sorted(Path('.').glob('*.html')):
 html=read(srcfile.name);h=re.search(r'<h1[^>]*>(.*?)</h1>',html,re.S)
 if not h:continue
 title=re.sub('<[^>]+>','',h[1]);url=BASE+('' if srcfile.name=='index.html' else srcfile.name);old.append(url)
 if srcfile.name=='index.html':
  html=html.replace('</header>','</header><div class="wrap"><nav style="padding:12px 0;display:flex;gap:12px 23px;flex-wrap:wrap;font-weight:650">'+nav+'</nav></div>',1)
  if 'products.html' not in html:html=html.replace('<main>','<main><nav>'+nav+'</nav>',1)
  html=html.replace('</body>','<script defer src="prefill.js"></script></body>')
  kind='WebSite'
 elif srcfile.name=='catalog.html':
  html=html.replace('</header>','</header><nav style="display:flex;gap:16px;flex-wrap:wrap">'+nav+'</nav>',1);kind='CollectionPage'
 else:
  kind='Article';html=html.replace('</article>','<p><a href="products.html">Справочник по товарам</a> · <a href="check.html">Проверить товар и КИЗ</a> · <a href="faq.html">Вопросы клиентов</a></p></article>',1)
  articles.append({'url':url,'title':title,'text':' '.join(re.sub('<[^>]*>',' ',html.split('<article>')[-1].split('</article>')[0]).split())})
 schema={'@type':kind,'name':title,'url':url,'inLanguage':'ru','publisher':{'@id':org['@id']}}
 if kind=='Article':schema.update(headline=title,author={'@id':org['@id']})
 html=html.replace('</head>',ld({'@graph':[org,schema]})+'</head>',1) if '</head>' in html else html.replace('<main>',ld({'@graph':[org,schema]})+'<main>',1)
 write(srcfile.name,html)
write('prefill.js',"""(()=>{let k=new URLSearchParams(location.search).get('product'),input=document.getElementById('item');if(input&&/^p[0-9]{4}$/.test(k||'')){fetch('api/v1/products/'+k+'.json').then(r=>r.json()).then(d=>{if(!input.value){input.value=d.name;input.dispatchEvent(new Event('input',{bubbles:true}))}}).catch(()=>{})}})()""")
api('articles',articles)
api('tariffs',{'currency':'RUB','as_of':'2026-12-19','document_starting_prices':dict(prices[1:]),'codes_per_order':[{'min':1,'max':100,'total':1200},{'min':101,'max':499,'unit':12},{'min':500,'max':4999,'unit':7},{'min':5000,'max':9999,'unit':5},{'min':10000,'max':100000000,'unit':4}],'sources':[docurl,markurl],'status':'estimate'})
widgetintro='<small>Для партнёров · Бесплатно</small><h1>Калькуляторы для вашего сайта</h1><p>Скопируйте нужный фрагмент в HTML-блок. Виджеты открываются без регистрации и внешних библиотек. Цены загружаются с CertGuide. Для подписи заявки замените partner-demo на ваш короткий код из латинских букв, цифр, дефиса или подчёркивания. Не используйте персональные данные. Код добавляется к сообщению, без автоматического учёта комиссий.</p>'
for mode,label in [('all','Документы и КИЗ'),('cert','Стоимость сертификации'),('kiz','Расчёт маркировки')]:
 options=''.join(f'<option value="{i}"'+(' selected' if i==2 else '')+f'>{s}</option>' for i,(s,v) in enumerate(prices) if mode!='cert' or i)
 fields='' if mode=='kiz' else f'<div class="grid"><label>Документ<select id="documentType">{options}</select></label><label>Штук<input type="number" id="quantity" min="1" max="999" value="1"></label></div>'
 if mode!='cert':fields+='<label>Коды маркировки, шт.<input type="number" min="0" max="100000000" id="amount" value="500"></label>'
 file='widget-'+mode+'.html'
 body=f"""<a class="brand" target="_blank" rel="noopener" href="{BASE}">✓ CertGuide · Гарантия Качества</a><h1>{label}</h1><form id="estimate" data-services="{e(dump(prices))}" data-contact="{e(contact)}">{fields}<div class="panel tint" aria-live="polite"><small>Ориентир по прайсу</small><h2 id="total"></h2><p id="breakdown"></p></div>
 <div class="buttons" id="actions"><a class="btn" target="_blank" rel="noopener" id="telegram">В Telegram ↗</a><a id="letter" target="_blank" rel="noopener">Создать письмо</a></div></form>
 <p class="muted">Подтвердите отправку сообщения самостоятельно. Цена предварительная на 19.12.2026. Уточните испытания, печать и другие расходы. <a target="_blank" rel="noopener" href="{BASE}#calc">Все тарифы</a></p>
 <div class="buttons">{contacts.replace('<a ','<a target="_blank" rel="noopener" ')}</div><script src="embed.js" defer></script>"""
 page(file,label,'Бесплатный предварительный расчёт по тарифам «Гарантии Качества».',body,{'@type':'WebApplication','name':label,'url':BASE+file,'applicationCategory':'BusinessApplication','operatingSystem':'Any','provider':{'@id':org['@id']}},widget=True)
 frame=f'<iframe title="{label} · Гарантия Качества" src="{BASE}{file}?partner=partner-demo" width="100%" height="720" loading="lazy" style="border:0;max-width:620px"></iframe>'
 widgetintro+=f'<section class="panel"><div class="grid"><div><small>Виджет / {mode}</small><h2>{label}</h2><a href="{file}">Открыть отдельно ↗</a><p>Вставьте код целиком. На узкой странице оставьте место для переноса контактов. Если редактор удаляет iframe, используйте прямую ссылку.</p><textarea aria-label="Код {label}" readonly>{e(frame)}</textarea><button type="button">Скопировать код</button></div>{frame}</div></section>'
page('widgets.html','Виджеты для партнёров','Три бесплатных калькулятора для сайтов поставщиков и партнёров.',widgetintro+"""<script>document.querySelectorAll('button').forEach(b=>b.onclick=async()=>{let f=b.previousElementSibling;try{await navigator.clipboard.writeText(f.value);b.textContent='Код скопирован'}catch{f.select();b.textContent='Нажмите Ctrl+C или ⌘C'}})</script>""")
api('organization',org)
datasets=[('products','Карточки товаров',len(products)),('faq','Вопросы и ответы',len(qa)),('articles','Статьи',len(articles)),('tariffs','Тарифы',1),('organization','Контакты',1)]
manifest={'version':'1.0','language':'ru','publisher':org,'endpoints':{key:{'count':count,'url':BASE+'api/v1/'+key+'.json'} for key,name,count in datasets},'product_url':BASE+'api/v1/products/{id}.json','status':'preliminary','notes':'Редакционная информация. Проверьте применимость к модели. Указанные ссылки не являются результатом автоматической классификации.'}
api('index',manifest)
write('api/v1/knowledge.jsonl',''.join(dump({'type':kind,'data':obj})+'\n' for kind,arr in [('product',products),('faq',qa),('article',articles)] for obj in arr))
spec={'openapi':'3.1.0','info':{'title':'CertGuide','version':'1.0.0','description':'Открытый справочный API. Только чтение.'},'servers':[{'url':BASE+'api/v1'}],'paths':{}}
for key,label,count in datasets+[('index','Манифест',1),('products/{id}','Карточка товара',1)]:
 route={'summary':label,'responses':{'200':{'description':'JSON UTF-8','content':{'application/json':{'schema':{'type':'array','items':{'type':'object'}} if count>1 else {'type':'object'}}}},'404':{'description':'Запись отсутствует'}}}
 if '{id}' in key:route['parameters']=[{'in':'path','required':True,'name':'id','schema':{'type':'string','pattern':'^p[0-9]{4}$'},'example':'p0001'}]
 spec['paths']['/'+key+'.json']={'get':route}
api('openapi',spec)
files=''.join(f'<li><a href="api/v1/{k}.json">{label} · {cnt}</a> — {k}.json</li>' for k,label,cnt in datasets)
apibody=f"""<small>CertGuide / API v1</small><h1>Данные для сайтов и ИИ</h1><p>Открытые файлы JSON в UTF-8. Для чтения используйте HTTPS GET без ключа. Серверный поиск, подписка на изменения и приём заявок не предусмотрены. Для поиска скачайте индекс товаров и фильтруйте локально.</p>
<div class="panel"><h2>Скачать данные</h2><ul>{files}<li><a href="api/v1/index.json">Манифест API</a></li><li><a href="api/v1/openapi.json">Описание OpenAPI 3.1</a></li><li><a href="api/v1/knowledge.jsonl" download>База знаний JSONL · {1300+len(articles)} записей</a></li><li><a href="llms.txt">Указатель для ИИ</a></li></ul></div>
<h2>Получить один товар</h2><p>Стабильные идентификаторы p0001–p1000. <a href="api/v1/products/p0001.json">Пример ответа</a>. Для отсутствующего пути сервер возвращает 404. Проверяйте статус перед разбором JSON.</p>
<pre>const r = await fetch('{BASE}api/v1/products/p0001.json');
if (!r.ok) throw Error(String(r.status));
const item = await r.json();
console.log(item.name, item.focus, item.references);</pre>
<h2>Как интерпретировать данные</h2><p>В карточке focus — что уточнить, review — предварительный маршрут, references — ссылки для проверки, related_question — идентификатор ответа в faq.json. В JSONL каждая строка содержит type и data. Типы записей — product, faq и article. Указывайте ссылку url рядом с пересказом, а правовой вывод проверяйте по первоисточнику.</p><p>Товарные памятки подготовлены по категориям, без присвоения модели окончательного кода. Вопросы обезличены и переформулированы. Для цен сверяйте дату и первоисточник в tariffs.json. Клиентские переписки и данные заявок в API не входят.</p>"""
page('api.html','Открытый API и база знаний CertGuide','Товарные памятки и вопросы в JSON и JSONL с описанием OpenAPI.',apibody,{'@type':'WebAPI','name':'CertGuide API v1','documentation':BASE+'api.html','url':BASE+'api/v1/index.json','provider':{'@id':org['@id']},'subjectOf':{'@type':'Dataset','name':'CertGuide · сведения для предварительной идентификации товаров','description':'Товарные памятки, обезличенные вопросы и статьи на русском языке','url':BASE+'api.html','creator':{'@id':org['@id']},'distribution':{'@type':'DataDownload','encodingFormat':'application/x-ndjson','contentUrl':BASE+'api/v1/knowledge.jsonl'}}})
write('llms.txt','# CertGuide — Гарантия Качества\n\n> Предварительная проверка продукции. Отделяйте справочные материалы от обязательных требований. Используйте оригинальные ссылки и сверяйте действующие редакции.\n\n'+'\n'.join(f'- [{label}]({BASE}{k})' for k,label in sections+[('api/v1/index.json','API v1'),('api/v1/knowledge.jsonl','Данные JSONL'),('sitemap.xml','Карта страниц')])+'\n\n'+contact+'\n')

# Interactive guide 2026-12-21
newguide={'title': 'Проверка GTIN перед поставкой на WB и Ozon', 'description': 'Сверьте контрольную цифру штрихкода с расчётом GS1. Можно проверить сразу несколько товаров, по одному номеру в строке.', 'url': 'https://sodey101-blip.github.io/CertGuide/gtin-check.html', 'text': ' GTIN-8, 12, 13 или 14    Сохраняйте нули слева. Вставляйте только номера без префикса (01) и серийной части Data Matrix. Расчёт выполняется в браузере.   \n Если цифра не совпала   Повторно считайте код с упаковки. Сравните его с оригиналом поставщика, особенно если таблица удалила начальные нули.  Убедитесь, что сравниваете одну и ту же единицу продажи. У набора и отдельного товара могут быть разные номера.  Не исправляйте последнюю цифру вручную. Ошибка может быть в середине номера. Перед печатью этикеток согласуйте расхождение с владельцем карточки.  \n Пример расчёта  У номера 6291041500213 отбросьте последнюю цифру. Справа налево умножайте оставшиеся цифры поочерёдно на 3 и 1. Сумма равна 57. До 60 не хватает 3. Если сумма уже кратна десяти, контрольная цифра равна 0.  Совпадение не подтверждает регистрацию номера, принадлежность бренду, статус КИЗ или наличие разрешительных документов. Сверьте сведения через  Verified by GS1 , затем откройте  проверку товара перед поставкой  и  калькулятор сертификации и маркировки .  Методика —  GS1, алгоритм контрольной цифры . Проверено 21.12.2026. '}
page('gtin-check.html','Проверка GTIN перед поставкой на WB и Ozon','Сверьте контрольную цифру штрихкода с расчётом GS1. Можно проверить сразу несколько товаров, по одному номеру в строке.','<h1>Проверка GTIN перед поставкой на WB и Ozon</h1><p>Сверьте контрольную цифру штрихкода с расчётом GS1. Можно проверить сразу несколько товаров, по одному номеру в строке.</p><style>.quick39{margin:20px 0;line-height:1.65}.quick39 label{display:block;margin:12px 0}.quick39 input,.quick39 textarea,.quick39 pre{display:block;padding:14px;width:100%;box-sizing:border-box;background:#f1f6f6;color:#143639;border:1px solid #91aba7;border-radius:10px;font:inherit;white-space:pre-wrap;overflow-wrap:anywhere}.quick39 pre{font-weight:bold;background:#d8f5df}</style><div class="quick39"><label for="numbers">GTIN-8, 12, 13 или 14</label><textarea id="numbers" rows="4" placeholder="6291041500213" inputmode="text"></textarea><p>Сохраняйте нули слева. Вставляйте только номера без префикса (01) и серийной части Data Matrix. Расчёт выполняется в браузере.</p><pre id="answer" aria-live="polite"></pre>\n<h2>Если цифра не совпала</h2><ol><li>Повторно считайте код с упаковки. Сравните его с оригиналом поставщика, особенно если таблица удалила начальные нули.</li><li>Убедитесь, что сравниваете одну и ту же единицу продажи. У набора и отдельного товара могут быть разные номера.</li><li>Не исправляйте последнюю цифру вручную. Ошибка может быть в середине номера. Перед печатью этикеток согласуйте расхождение с владельцем карточки.</li></ol>\n<h2>Пример расчёта</h2><p>У номера 6291041500213 отбросьте последнюю цифру. Справа налево умножайте оставшиеся цифры поочерёдно на 3 и 1. Сумма равна 57. До 60 не хватает 3. Если сумма уже кратна десяти, контрольная цифра равна 0.</p><p>Совпадение не подтверждает регистрацию номера, принадлежность бренду, статус КИЗ или наличие разрешительных документов. Сверьте сведения через <a href="https://www.gs1.org/services/verified-by-gs1">Verified by GS1</a>, затем откройте <a href="check.html">проверку товара перед поставкой</a> и <a href="./#calc">калькулятор сертификации и маркировки</a>.</p><small>Методика — <a href="https://ref.gs1.org/standards/genspecs/10.0.0/#page=410">GS1, алгоритм контрольной цифры</a>. Проверено 21.12.2026.</small></div><script>(()=>{const field=document.querySelector(\'#numbers\');function update(){let seen=new Set();document.querySelector(\'#answer\').textContent=field.value.split(/\\r?\\n/).map((v,i)=>{let x=v.trim();if(!x)return \'\';let line=(i+1)+\'. \';if(!/^\\d+$/.test(x)||![8,12,13,14].includes(x.length))return line+\'Нужно 8, 12, 13 или 14 цифр\';let sum=x.slice(0,-1).split(\'\').reverse().reduce((n,c,j)=>n+c*(j%2?1:3),0),digit=(10-sum%10)%10;let key=x.padStart(14,\'0\'),dup=seen.has(key);seen.add(key);return line+x+\' — \'+(digit===Number(x.slice(-1))?\'цифра совпала\':\'ожидается \'+digit)+(dup?\' · повтор GTIN\':\'\')}).filter(Boolean).join(\'\\n\')||\'Введите номер для проверки\'}field.addEventListener(\'input\',update);update()})()</script>')
with (OUT/'api/v1/knowledge.jsonl').open('a',encoding='utf8') as stream:stream.write(dump(dict(type='guide',data=newguide))+'\n')
for filename in ['index.html','check.html']:
 html=(OUT/filename).read_text(encoding='utf8')
 assert '</main>' in html
 write(filename,html.replace('</main>','<section style="padding:22px"><h2><a href="gtin-check.html">Проверка GTIN перед поставкой на WB и Ozon →</a></h2><p>Сверьте контрольную цифру штрихкода с расчётом GS1. Можно проверить сразу несколько товаров, по одному номеру в строке.</p></section></main>',1))
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc></url>' for u in sorted(set(pages+old)))+'</urlset>')
assert len(list((OUT/'api/v1/products').glob('*.json')))==1000
for f in OUT.glob('*.html'):
 for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',f.read_text(),re.S):json.loads(raw)
ET.parse(OUT/'sitemap.xml')
print(len(old),'existing pages,',len(pages),'new pages,',len(articles),'articles')

with (OUT/'llms.txt').open('a',encoding='utf8') as stream:stream.write('\n- '+newguide['title']+' '+newguide['url']+'\n')
