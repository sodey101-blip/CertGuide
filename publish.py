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
 if f.is_file() and f.suffix in ('.html','.css','.js','.md','.json','.xml','.webp') and f.name not in ('sources.json','questions.json'):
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
wb_return = 'market-05.html'
wb_date = '2026-12-25'
wb_sources = [
 'https://markirovka.ru/knowledge/tovarnye-gruppy/legkaya-promishlennost/vozvrat-v-oborot-legprom',
 'https://markirovka.ru/knowledge/tovarnye-gruppy/obschie-voprosy-gis/vernuli-tovar-s-brakom-obyazatelno-li-provodit-ego-peremarkirovku',
 'https://seller.wildberries.ru/instructions/ru/ru/material/step-two-items-packing-and-labeling-in-fbs']
wb_desc = 'Возврат одежды с Wildberries. Как сверить КИЗ с заказом, отличить возврат в оборот от перемаркировки и разобрать спорные единицы перед новой поставкой.'
iso_pages=('iso-05.html','iso-01.html','docs-08.html')
iso_date='2026-12-30'
iso_refs=['https://www.iafcertsearch.org/','https://support.iafcertsearch.org/verifiers/getting-started/certificate-verification-guide','https://www.iafcertsearch.org/enquiry']
iso_desc='Как проверить ISO 9001 поставщика в IAF CertSearch, сопоставить завод и область сертификации и запросить подтверждение, если номер не найден.'
iso_body=f"""
<p><strong>Сертификат ISO 9001 найден и активен. Можно ли считать завод проверенным?</strong> Только если документы связывают нужную площадку и операцию с областью сертификации. Например, запись о продаже светильников сама по себе не подтверждает, что система менеджмента качества охватывает их сборку на другом заводе.</p>
<h2>Что сверить перед заказом у поставщика из Китая</h2>
<ol><li><strong>Прочтите условие закупки.</strong> Выпишите, чья система менеджмента должна быть сертифицирована по договору — продавца, изготовителя или обоих. Для каждого составьте отдельную строку проверки.</li>
<li><strong>Найдите запись.</strong> В <a href="{iso_refs[0]}">IAF CertSearch</a> введите номер сертификата. Если результата нет, повторите поиск по полному названию организации из документа. Торговая марка на упаковке может отличаться от юридического наименования.</li>
<li><strong>Проверьте актуальность.</strong> Сравните номер, стандарт, организацию и выдавший орган с PDF. Посмотрите статус и дату последнего обновления. Если статус отличается от Active или данные противоречат друг другу, запросите подтверждение у органа до принятия решения.</li>
<li><strong>Найдите производственную операцию.</strong> Прочтите поле Scope целиком. Sales означает продажи, manufacture — производство, assembly — сборку. Сверьте, о каких изделиях идёт речь. Перевод одного слова без контекста недостаточен.</li>
<li><strong>Сопоставьте адреса.</strong> Попросите полное приложение с перечнем площадок и функциями каждой. Найдите адрес фактической сборки из спецификации заказа. Если в приложении несколько заводов, проверьте именно тот, которому передадут заказ.</li></ol>
<h2>Три возможных результата сверки</h2>
<div class="case"><strong>Условный пример.</strong> Покупатель требует ISO 9001 для сборки светильников. Договор подписывает торговая компания, производство ведёт отдельное юрлицо.
<ul><li><b>Подтверждено в пределах требования.</b> У изготовителя есть актуальная запись, в приложении указан нужный цех и сборка светильников. Сохраните запись и соответствующую страницу приложения. Качество конкретной партии проверяют отдельно.</li>
<li><b>Подтверждены только продажи.</b> В записи продавца указана оптовая торговля. Запросите документ изготовителя. Если по договору проверяли исключительно торговую деятельность продавца, вывод будет другим.</li>
<li><b>Не хватает сведений.</b> Производство упомянуто, но адрес завода отсутствует. Запросите приложение или письменный ответ выдавшего органа. Не переносите вывод на все предприятия группы.</li></ul></div>
<h2>Что делать, если номера нет в IAF CertSearch</h2>
<p>Пустая выдача сама по себе не доказывает подделку. Уточните, о какой системе сертификации идёт речь. Сервис предназначен для проверки аккредитованной сертификации систем менеджмента. Для документа другой системы проверьте её собственный реестр и условия закупки. Найдите контакт органа независимо от ссылки в присланном файле.</p>
<h3>Образец запроса в орган по сертификации</h3>
<p>Просим подтвердить текущий статус сертификата [номер] по ISO 9001, выданного [организация]. Входит ли в область сертификации [операция с товаром] по адресу [площадка]? Просим указать актуальную редакцию приложения и ссылку на запись.</p>
<h3>Как зафиксировать результат</h3><p>В карточке поставщика сохраните дату сверки, ссылку, номер, статус, точную цитату из Scope, адрес площадки, страницу приложения и вывод по условию договора. Если поставщик сменит завод, повторите сверку для нового адреса.</p>
<p>Для поставки проверьте отдельно, <a href="docs-01.html">какой документ нужен на продукцию</a>. Предварительный расчёт доступен в <a href="./#calc">калькуляторе услуг</a>.</p>
<p class="muted">Проверено 30 декабря 2026 года. Источники — <a href="{iso_refs[1]}">руководство IAF CertSearch</a> и <a href="{iso_refs[2]}">форма проверки у выдавшего органа</a>. Порядок сверки — рекомендация для закупщика.</p>
"""

def wb_update(html):
 body = """<p><b>Нужен ли новый КИЗ?</b> Сам по себе возврат одежды с Wildberries не означает, что нужен новый код. Сначала сопоставьте конкретную вещь с заказом и проверьте, был ли её код выведен из оборота. Если Data Matrix цел и принадлежит этой вещи, проверьте историю операций до заказа новых кодов.</p>
<p class="muted">Проверено 25 декабря 2026 года. Разбор для маркируемой одежды в России при продаже физическому лицу. Для других товарных групп и сделок между организациями проверьте отдельные правила.</p>
<h2>Отказ на выдаче или возврат после покупки?</h2>
<p>В первом случае начните с проверки, состоялась ли продажа. Во втором найдите документы продажи и возврата. Место, куда Wildberries отправил вещь после отказа по FBS, само по себе не подтверждает её статус в «Честном знаке».</p>
<ol><li>Сохраните номер заказа и акт возврата. Сверьте артикул, размер и цвет на вещи, бирке и упаковке.</li>
<li>Отсканируйте именно Data Matrix. Сравните код экземпляра с данными отгрузки. Два одинаковых худи могут иметь один GTIN и разные серийные номера.</li>
<li>В личном кабинете «Честного знака» проверьте статус, последнее основание выбытия и обработанные документы. Уточните, кто передал сведения по вашей схеме продажи. Не дублируйте уже проведённый возврат.</li></ol>
<h2>Что делать по результатам сверки</h2>
<div style="overflow:auto"><table style="width:100%;text-align:left;border-spacing:12px"><thead><tr><th>Что обнаружили</th><th>Следующий шаг</th></tr></thead><tbody>
<tr><td>Код совпал и уже в обороте</td><td>Сверьте принадлежность товара и документы. Если расхождений нет, повторно подавать возврат только из-за поступления коробки не нужно.</td></tr>
<tr><td>Код совпал, но выбыл при продаже</td><td>Проверьте, принят ли документ возврата. Если операция отсутствует, согласуйте её с ответственным участником. Для дистанционной продажи в личном кабинете предусмотрен соответствующий вид возврата. Дождитесь обработки и снова проверьте статус.</td></tr>
<tr><td>Кода нет или он повреждён, экземпляр невозможно идентифицировать по маркировке</td><td>Отложите вещь. Если она предназначена для перепродажи, собственник может выполнить перемаркировку. Выберите причину по исходной операции, например «Возврат в случае дистанционной продажи». Не копируйте этикетку соседней вещи.</td></tr>
<tr><td>Код читается, но относится к другому экземпляру</td><td>Зафиксируйте расхождение и запросите проверку у площадки. Не оформляйте возврат по чужому коду. Сначала установите, что именно вернулось.</td></tr></tbody></table></div>
<p><b>Исключение для брака.</b> Если при таком возврате товар без пригодного кода оказался бракованным и его больше не предложат к продаже ни покупателю, ни другой организации, оператор указывает, что перемаркировка не требуется. Зафиксируйте решение о дальнейшей судьбе вещи отдельно.</p>
<div class="case"><h2>Пример склада с 12 возвратами</h2><p>Условно у семи худи код совпал и уже в обороте, у трёх код цел, но числится выбывшим после продажи, у одного потеряна бирка, ещё у одного не совпал серийный номер. Все вещи предполагается продать снова.</p><p>Из 12 возвратов только один сразу попадает на проверку необходимости перемаркировки. Три требуют сверки возвратных документов, один — разбора расхождения. Если идентичность вещи без бирки подтверждена другими данными и выбран путь перемаркировки, в <a href="./#calc">калькулятор КИЗ</a> для этой операции внесите одну единицу.</p></div>
<h2>Что записать в журнал приёмки</h2><p>Одна строка на вещь. Укажите номер заказа, артикул и размер, совпадение кода, статус и дату проверки, документ последней операции, решение и ответственного. Полные коды и сведения покупателей в публичных обращениях не размещайте.</p>
<p><a href="gtin-check.html">Проверка GTIN</a> поможет проверить формат товарного номера. Принадлежность серийного номера и статус в ГИС МТ она не подтверждает.</p>
<h2>Первоисточники</h2><ul>"""
 body += ''.join('<li><a href="'+url+'">'+label+'</a></li>' for url,label in zip(wb_sources,['Честный знак — возврат одежды в оборот, 21.12.2026','Честный знак — исключение для брака','Wildberries — маркировка заказов и отказ покупателя по FBS']))+'</ul>'
 html=html[:html.index('</h1>')+5]+body+html[html.index('<h2>Как подготовить запрос'):]
 return re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+wb_desc+'">',html, count=1)

diag_date='2026-12-28'
diag_files=('codes-04.html','market-04.html','market-09.html')
diag_sources=['https://markirovka.ru/knowledge/fast_start/start/proverka-skanera-data-matrix-instruktsiya','https://seller.wildberries.ru/instructions/ru/ru/material/kiz-common-errors']
diag_desc='Что делать, если КИЗ не читается или площадка отклоняет код. Проверьте сканер, этикетку, соответствие товара и историю операций без загрузки кодов.'
diag_body="""<section id="diagnosis"><h2>Почему КИЗ не проходит проверку перед поставкой на WB или Ozon?</h2>
<p>Сначала прочитайте на том же рабочем месте другую заведомо исправную этикетку Data Matrix. Затем проверьте спорную этикетку вторым устройством. Если оба устройства её читают, сверьте товар и историю кода до перепечатки.</p>
<p>Выберите наблюдаемый результат. Подсказка работает в браузере без ввода кодов, обращения в ГИС МТ или отправки заявки. Она не подтверждает допуск к продаже.</p>
<div class="card"><label>Что произошло?<select id="symptom">
<option>Код не считывается</option><option>Прочитан другой размер или артикул</option><option>Один код встречается дважды</option><option>Код читается, площадка отклоняет его</option></select></label>
<label id="control">Исправная этикетка на этом рабочем месте<select id="sample"><option>Ещё не проверяли</option><option>Читается</option><option>Не читается</option></select></label>
<label id="second">Спорная этикетка на другом устройстве<select id="other"><option>Ещё не проверяли</option><option>Читается</option><option>Не читается</option></select></label>
<p aria-live="polite"><b id="advice">Начните с контрольного сканирования.</b></p></div>
<h2>Как проверить вывод</h2>
<ol><li><b>Печать.</b> Если исправная этикетка читается, а спорная не читается на двух устройствах, осмотрите сгиб, блики плёнки и перекрытие складским стикером. Отложите экземпляр. Не наклеивайте на него код другой вещи.</li>
<li><b>Оборудование.</b> Если на другом устройстве код читается, сравните настройки сканеров и передачу данных в складскую программу. Звуковой сигнал ещё не доказывает, что программа получила строку целиком. Проведите тест в режиме без оформления отгрузки.</li>
<li><b>Несовпадение.</b> Сравните вариант товара в заказе с биркой и карточкой. При совпадении GTIN у двух одинаковых товаров отдельно сравните серийные номера. Повтор в файле может означать двойное сканирование одной вещи.</li>
<li><b>Отказ после чтения.</b> Запишите точный текст ошибки, схему поставки и этап отказа. Сверьте статус экземпляра и обработку последнего документа в личном кабинете «Честного знака». Для возврата одежды действует <a href="market-05.html">отдельный порядок проверки</a>.</li></ol>
<div class="case"><h2>Условный пример с двумя коробами</h2><p>В первом коробе 20 футболок, во втором 15. В файле 35 строк и 34 уникальных кода экземпляра. Если один предмет отсканировали дважды, ещё один могли пропустить. Простое удаление повтора оставит 34 строки на 35 вещей. Разложите единицы по коробам, повторите сверку поштучно и сравните два списка. Если одинаковый код действительно нанесён на две вещи, отложите обе до выяснения причины.</p></div>
<p><a href="gtin-check.html">Проверить GTIN и повторы</a> · <a href="market-04.html">Разобрать отказ Ozon</a> · <a href="./#calc">Оценить стоимость КИЗ</a>. В расчёт включайте только подтверждённую потребность в новых кодах.</p>
<p>Проверено 28 декабря 2026 года. Источники для сверки — <a href="%s">инструкция «Честного знака» по сканерам</a> и <a href="%s">справка Wildberries об ошибках КИЗ</a>. Алгоритм складской проверки составлен для самопроверки. Причину отказа Ozon уточняйте по сообщению в кабинете конкретной поставки.</p></section>"""%tuple(diag_sources)
diag_js="""<script>
(()=>{
const el=id=>document.getElementById(id),idx=id=>el(id).selectedIndex;
function run(){
 const issue=idx('symptom'),sample=idx('sample'),other=idx('other');
 el('control').hidden=el('second').hidden=issue!==0;
 const steps=['','Сверьте вариант товара с заданием на печать. Перепечатка прежнего изображения несоответствие не исправит.','Пересканируйте физические единицы отдельно. Отличите повтор записи от двух одинаковых этикеток.','Проверьте, какой код отклонён — логистический или товарный. Для КИЗ сопоставьте статус, историю и сообщение площадки.'];
 el('advice').textContent=steps[issue]||(!sample?'Проверьте исправную этикетку на этом рабочем месте.':!other?'Проверьте спорную этикетку на другом рабочем устройстве.':other===1?'Код удалось прочитать. Проверьте первое рабочее место и передачу данных в программу.':sample===1?'Вероятна проблема этикетки. Осмотрите печать и упаковку, отложите единицу.':'Причина пока не установлена. Проверьте исправную этикетку на втором устройстве и отдельно протестируйте первое рабочее место.');
}
for(const id of ['symptom','sample','other'])el(id).addEventListener('change',run);
run();
})();
</script>"""
def diagnostic(html,fn):
 if fn==diag_files[0]:
  html=html[:html.index('</h1>')+5]+diag_body+html[html.index('<h2>Как подготовить запрос'):]
  html=re.sub(r'<meta name="description" content="[^"]*">','<meta name="description" content="'+diag_desc+'">',html,count=1)
  return html.replace('</body>',diag_js+'</body>')
 return html.replace('</h1>','</h1><p><a href="codes-04.html#diagnosis">Определить причину ошибки КИЗ без ввода кода →</a></p>',1)

parts_pages=('import-02.html','import-01.html','codes-06.html')
parts_date='2027-01-01'
parts_refs=['https://eec.eaeunion.org/comission/department/catr/ett/','https://eec.eaeunion.org/upload/files/catr/ett/ОПИ_сокращения_доп.ед.изм.pdf']
parts_desc='Как описать разобранный товар из Китая для подбора ТН ВЭД ЕАЭС. Сравните готовый комплект, неполную поставку и запасные детали по упаковочному листу.'
parts_body=f"""
<p><strong>Фабрика указала в инвойсе «parts». Можно ли сразу заявлять детали?</strong> Одного слова в инвойсе недостаточно. Если целое изделие представлено в разобранном виде, по правилу 2а его можно классифицировать как собранное. Для некомплектного изделия важно, сохраняет ли оно основное свойство готового товара. Начните с текста позиции и примечаний по правилу 1.</p>
<h2 id="boxes">Одна модель в нескольких коробках</h2>
<p>Условный пример для стеллажа из Китая. На схеме сборки одной модели указаны две боковины, пять полок и один пакет крепежа. Все коробки предъявляют вместе. Сравните три варианта одной заявки на десять стеллажей.</p>
<div style="overflow:auto"><table><thead><tr><th>Фактическая поставка</th><th>Что проверить до выбора кода</th></tr></thead><tbody>
<tr><td>20 боковин, 50 полок, 10 пакетов</td><td>По количеству сходятся 10 комплектов. Сверьте артикулы и размеры. По схеме выясните, достаточно ли сборки или предстоит доработка деталей.</td></tr>
<tr><td>20 боковин, 48 полок, 10 пакетов</td><td>Не хватает двух полок. Полных комплектов по перечню максимум девять. Узнайте, где недостача и как она влияет на функцию изделия. Арифметика сама по себе не определяет код десятого стеллажа.</td></tr>
<tr><td>20 боковин, 52 полки, 10 пакетов</td><td>Две полки сверх спецификации. Уточните, запасные ли они, и выделите их в сверке для отдельной оценки. Не распределяйте излишек по комплектам автоматически.</td></tr>
</tbody></table></div>
<h2>Что запросить у фабрики до отгрузки</h2>
<ol><li>Сопоставьте каждую модель с чертежом и ведомостью деталей на одну единицу. Для разных размеров заведите отдельные строки.</li>
<li>В упаковочном листе отметьте номера коробок, количество деталей по артикулам и отдельно запасные части. Приложите фото маркировки коробок.</li>
<li>Получите перечень операций после ввоза. Если панели ещё нужно раскроить, передайте описание обработки специалисту по классификации.</li>
<li>Сопоставьте материал, назначение, способ установки и комплектность с действующей редакцией ТН ВЭД. Попросите показать, какое примечание или признак отличает выбранную позицию от соседней.</li></ol>
<p><strong>Если коробки идут разными поставками,</strong> отдельно укажите даты и состав каждой партии. Вывод для одновременно представленного комплекта нельзя автоматически переносить на разные декларации. До первой отправки уточните порядок декларирования у таможенного представителя.</p>
<h2>Текст запроса поставщику</h2>
<blockquote>Пришлите для каждой модели схему сборки, состав материалов и таблицу с графами «артикул детали», «на одно изделие», «номер коробки», «фактически в коробке», «запас». Отметьте, какие операции, кроме сборки, выполняет покупатель. Укажите, что отправите позже.</blockquote>
<p>Это рабочая памятка для подготовки описания. Код конкретной модели здесь не присваивается. После классификации <a href="codes-06.html">сверьте применимость маркировки</a>. Калькулятор ниже оценивает оформление документов и КИЗ, таможенные платежи в него не входят.</p>
<p class="muted">Проверено 1 января 2027 года по материалам ЕЭК. <a href="{parts_refs[0]}">ТН ВЭД ЕАЭС и ЕТТ ЕАЭС</a> · <a href="{parts_refs[1]}">Основные правила интерпретации, 1 и 2а (PDF)</a>. При выборе редакции учитывайте дату вступления изменений в силу.</p>
"""

old=[];articles=[]
for srcfile in sorted(Path('.').glob('*.html')):
 html=read(srcfile.name);h=re.search(r'<h1[^>]*>(.*?)</h1>',html,re.S)
 if not h:continue
 title=re.sub('<[^>]+>','',h[1]);url=BASE+('' if srcfile.name=='index.html' else srcfile.name);old.append(url)
 if srcfile.name==parts_pages[0]:
  html=html[:html.index('</h1>')+5]+parts_body+html[html.index('<a class="btn"'):]
  html=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{parts_desc}">',html)
  html=html.replace('<title>'+title+' ·','<title>ТН ВЭД для разобранного товара из Китая — сверка комплекта ·')
 elif srcfile.name in parts_pages[1:]:
  html=html.replace('</article>','<p><a href="import-02.html#boxes">Сверить комплект по коробкам перед выбором ТН ВЭД</a></p></article>')
 if srcfile.name==iso_pages[0]:
  html=html[:html.index('</h1>')+5]+iso_body+html[html.index('<a class="btn"'):]
  html=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{iso_desc}">',html)
  html=html.replace('<title>'+title+' ·','<title>Как проверить ISO 9001 поставщика и адрес завода ·')
 elif srcfile.name in iso_pages[1:]:
  html=html.replace('</article>','<p><a href="iso-05.html">Проверить ISO 9001 поставщика и адрес завода в приложении</a></p></article>')
 if srcfile.name in diag_files:html=diagnostic(html,srcfile.name)
 if srcfile.name==wb_return:html=wb_update(html)
 if srcfile.name=='market-06.html':html=html.replace('</article>','<p><a href="market-05.html">Разобрать 12 возвратов одежды с WB по статусам КИЗ →</a></p></article>',1)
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
 if srcfile.name in parts_pages:
  schema.update(dateModified=parts_date)
  articles[-1].update(dateModified=parts_date)
 if srcfile.name==parts_pages[0]:
  schema.update(description=parts_desc,citation=parts_refs)
  articles[-1].update(sources=parts_refs)
 if srcfile.name in iso_pages:schema.update(dateModified=iso_date)
 if srcfile.name==iso_pages[0]:
  schema.update(description=iso_desc,citation=iso_refs)
  articles[-1].update(dateModified=iso_date,sources=iso_refs)
 if srcfile.name==diag_files[0]:schema.update(dateModified=diag_date,description=diag_desc,citation=diag_sources)
 if srcfile.name==wb_return:schema.update(dateModified=wb_date,citation=wb_sources,description=wb_desc)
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

feature39=[('mebel-rf.html', 'Сертификация мебели под своей маркой в России', 'Как сверить документы фабрики с собственной коллекцией?', 'Сведите в одну таблицу торговое название, модель изготовителя, назначение мебели и адрес производства. Запросите приложение к документу и проверьте описание продукции. Одного совпадения фотографии недостаточно.', '<p>Сведите в одну таблицу торговое название, модель изготовителя, назначение мебели и адрес производства. Запросите приложение к документу и проверьте описание продукции. Одного совпадения фотографии недостаточно.</p><h2>Пример ситуации</h2><p>Фабрика называет кресло K-10, продавец — «Линия». Попросите подтверждение связи двух обозначений. Если есть детский вариант, отдельно укажите его назначение и возрастную группу для оценки специалистом.</p><section style="display:block;padding:22px;border-radius:18px;background:#ebf2ee;color:#143735" id="list39"><h2 style="color:inherit;font-size:25px">Что подготовить</h2><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Модель и артикул</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Назначение и материалы</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Изготовитель и площадка</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Макет этикетки и приложение</label><output aria-live="polite">Готово 0 из 4</output><p><b>Каким документом связаны обозначение в каталоге и модель изготовителя?</b></p><button onclick="window.print()" style="cursor:pointer;padding:12px;border-radius:16px;background:#154735;color:white">Распечатать список</button></section><script>(()=>{const b=document.getElementById(\'list39\');b.onchange=()=>b.querySelector(\'output\').textContent=\'Готово \'+b.querySelectorAll(\'input:checked\').length+\' из 4\'})()</script><p>Источники для сверки на 21.12.2026 — <a href="https://eec.eaeunion.org/comission/department/deptexreg/tr/bezopMebelProd.php">ТР ТС 025/2012</a>. Это предварительный разбор. Применимость требований проверяют по характеристикам конкретной продукции.</p><p><a href="./#calc">Калькулятор сертификации и маркировки</a> · <a href="check.html">Проверка перед поставкой</a></p><p><a style="text-decoration:underline" href="p0304.html">Открыть связанную памятку →</a></p><h2 id="guide">Читайте также</h2><p><a style="text-decoration:underline" href="ryukzak-rf.html">Городской или дошкольный рюкзак для маркетплейса ↗</a></p><p><a style="text-decoration:underline" href="svet-rf.html">Импорт светильников из Китая в РФ ↗</a></p><p><a style="text-decoration:underline" href="udlinitel-rf.html">Проверка документов на партию удлинителей ↗</a></p><p><a style="text-decoration:underline" href="kiz-rf.html">Маркировка «Честный знак» и КИЗ при смене артикула ↗</a></p>'), ('ryukzak-rf.html', 'Городской или дошкольный рюкзак для маркетплейса', 'Что проверить перед оформлением документов для продажи в РФ?', 'Сравните назначение и возраст пользователя в спецификации, на этикетке и в карточках WB и Ozon. Если они противоречат друг другу, сначала выясните фактическое назначение у изготовителя. Не выбирайте категорию по одному названию раздела маркетплейса.', '<p>Сравните назначение и возраст пользователя в спецификации, на этикетке и в карточках WB и Ozon. Если они противоречат друг другу, сначала выясните фактическое назначение у изготовителя. Не выбирайте категорию по одному названию раздела маркетплейса.</p><h2>Пример ситуации</h2><p>У поставщика одна серия из двух размеров. На маленькой модели указано «для дошкольников», на большой — «городской». Разнесите их по разным строкам и приложите фотографии обеих этикеток.</p><section style="display:block;padding:22px;border-radius:18px;background:#ebf2ee;color:#143735" id="list39"><h2 style="color:inherit;font-size:25px">Что подготовить</h2><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Возраст и назначение</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Материалы верха и подкладки</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Артикулы по размерам</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Фотографии ярлыков</label><output aria-live="polite">Готово 0 из 4</output><p><b>Какой регламент применим к каждой модели с учётом возраста пользователя?</b></p><button onclick="window.print()" style="cursor:pointer;padding:12px;border-radius:16px;background:#154735;color:white">Распечатать список</button></section><script>(()=>{const b=document.getElementById(\'list39\');b.onchange=()=>b.querySelector(\'output\').textContent=\'Готово \'+b.querySelectorAll(\'input:checked\').length+\' из 4\'})()</script><p>Источники для сверки на 21.12.2026 — <a href="https://eec.eaeunion.org/comission/department/deptexreg/tr/bezopDeti.php">ТР ТС 007/2011</a> · <a href="https://eec.eaeunion.org/comission/department/deptexreg/tr/bezopProductLegkProm.php">ТР ТС 017/2011</a>. Это предварительный разбор. Применимость требований проверяют по характеристикам конкретной продукции.</p><p><a href="./#calc">Калькулятор сертификации и маркировки</a> · <a href="check.html">Проверка перед поставкой</a></p><p><a style="text-decoration:underline" href="p0113.html">Открыть связанную памятку →</a></p><h2 id="guide">Читайте также</h2><p><a style="text-decoration:underline" href="mebel-rf.html">Сертификация мебели под своей маркой в России ↗</a></p><p><a style="text-decoration:underline" href="svet-rf.html">Импорт светильников из Китая в РФ ↗</a></p><p><a style="text-decoration:underline" href="udlinitel-rf.html">Проверка документов на партию удлинителей ↗</a></p><p><a style="text-decoration:underline" href="kiz-rf.html">Маркировка «Честный знак» и КИЗ при смене артикула ↗</a></p>'), ('svet-rf.html', 'Импорт светильников из Китая в РФ', 'Как описать комплект со сменным блоком питания?', 'Запросите фото маркировки самого светильника и каждого блока питания. Укажите источник питания, комплектацию, управление и вариант поставки. Разделите в перечне готовый комплект и отдельно продаваемые компоненты.', '<p>Запросите фото маркировки самого светильника и каждого блока питания. Укажите источник питания, комплектацию, управление и вариант поставки. Разделите в перечне готовый комплект и отдельно продаваемые компоненты.</p><h2>Пример ситуации</h2><p>Один артикул продаётся с адаптером, второй — без него. Вместо общей строки «светильники» укажите, что лежит в каждой коробке. Проверьте, отражены ли обе комплектации в техническом описании.</p><section style="display:block;padding:22px;border-radius:18px;background:#ebf2ee;color:#143735" id="list39"><h2 style="color:inherit;font-size:25px">Что подготовить</h2><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Модель светильника</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Входные и выходные параметры адаптера</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Фото комплекта</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Инструкция и список вариантов</label><output aria-live="polite">Готово 0 из 4</output><p><b>Нужно ли отдельно оценить адаптер, если его будут продавать как запасную часть?</b></p><button onclick="window.print()" style="cursor:pointer;padding:12px;border-radius:16px;background:#154735;color:white">Распечатать список</button></section><script>(()=>{const b=document.getElementById(\'list39\');b.onchange=()=>b.querySelector(\'output\').textContent=\'Готово \'+b.querySelectorAll(\'input:checked\').length+\' из 4\'})()</script><p>Источники для сверки на 21.12.2026 — <a href="https://eec.eaeunion.org/comission/department/deptexreg/tr/Down_Volt.php">ТР ТС 004/2011</a> · <a href="https://eec.eaeunion.org/comission/department/deptexreg/tr/EMS.php">ТР ТС 020/2011</a>. Это предварительный разбор. Применимость требований проверяют по характеристикам конкретной продукции.</p><p><a href="./#calc">Калькулятор сертификации и маркировки</a> · <a href="check.html">Проверка перед поставкой</a></p><p><a style="text-decoration:underline" href="p0678.html">Открыть связанную памятку →</a></p><h2 id="guide">Читайте также</h2><p><a style="text-decoration:underline" href="mebel-rf.html">Сертификация мебели под своей маркой в России ↗</a></p><p><a style="text-decoration:underline" href="ryukzak-rf.html">Городской или дошкольный рюкзак для маркетплейса ↗</a></p><p><a style="text-decoration:underline" href="udlinitel-rf.html">Проверка документов на партию удлинителей ↗</a></p><p><a style="text-decoration:underline" href="kiz-rf.html">Маркировка «Честный знак» и КИЗ при смене артикула ↗</a></p>'), ('udlinitel-rf.html', 'Проверка документов на партию удлинителей', 'Какие отличия моделей передать специалисту по сертификации?', 'Сопоставьте маркировку образца с перечнем моделей, заявленной нагрузкой, длиной кабеля и составом функций. Для изделий с электроникой приложите описание дополнительных модулей. До отгрузки уточните охват каждого исполнения.', '<p>Сопоставьте маркировку образца с перечнем моделей, заявленной нагрузкой, длиной кабеля и составом функций. Для изделий с электроникой приложите описание дополнительных модулей. До отгрузки уточните охват каждого исполнения.</p><h2>Пример ситуации</h2><p>Поставщик добавил версию с USB к базовой модели. Суффикс U отсутствует в приложении. Запросите расшифровку обозначений и проверьте, включает ли описание исполнение с зарядным модулем.</p><section style="display:block;padding:22px;border-radius:18px;background:#ebf2ee;color:#143735" id="list39"><h2 style="color:inherit;font-size:25px">Что подготовить</h2><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Модель и суффиксы</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Фото маркировки</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Параметры кабеля и нагрузки</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Описание электроники и перечень партии</label><output aria-live="polite">Готово 0 из 4</output><p><b>Какие отличия влияют на выбор образцов для испытаний?</b></p><button onclick="window.print()" style="cursor:pointer;padding:12px;border-radius:16px;background:#154735;color:white">Распечатать список</button></section><script>(()=>{const b=document.getElementById(\'list39\');b.onchange=()=>b.querySelector(\'output\').textContent=\'Готово \'+b.querySelectorAll(\'input:checked\').length+\' из 4\'})()</script><p>Источники для сверки на 21.12.2026 — <a href="https://eec.eaeunion.org/comission/department/deptexreg/tr/Down_Volt.php">ТР ТС 004/2011</a> · <a href="https://eec.eaeunion.org/comission/department/deptexreg/tr/EMS.php">ТР ТС 020/2011</a>. Это предварительный разбор. Применимость требований проверяют по характеристикам конкретной продукции.</p><p><a href="./#calc">Калькулятор сертификации и маркировки</a> · <a href="check.html">Проверка перед поставкой</a></p><p><a style="text-decoration:underline" href="p0693.html">Открыть связанную памятку →</a></p><h2 id="guide">Читайте также</h2><p><a style="text-decoration:underline" href="mebel-rf.html">Сертификация мебели под своей маркой в России ↗</a></p><p><a style="text-decoration:underline" href="ryukzak-rf.html">Городской или дошкольный рюкзак для маркетплейса ↗</a></p><p><a style="text-decoration:underline" href="svet-rf.html">Импорт светильников из Китая в РФ ↗</a></p><p><a style="text-decoration:underline" href="kiz-rf.html">Маркировка «Честный знак» и КИЗ при смене артикула ↗</a></p>'), ('kiz-rf.html', 'Маркировка «Честный знак» и КИЗ при смене артикула', 'Как проверить сопоставление товара перед поставкой на WB и Ozon?', 'Разделите внутренний артикул продавца, GTIN товарной позиции и индивидуальный код маркировки. Сначала выясните, что именно поменялось в товаре или упаковке. Потребность в новых идентификаторах уточняйте для своей товарной группы.', '<p>Разделите внутренний артикул продавца, GTIN товарной позиции и индивидуальный код маркировки. Сначала выясните, что именно поменялось в товаре или упаковке. Потребность в новых идентификаторах уточняйте для своей товарной группы.</p><h2>Пример ситуации</h2><p>В учётной системе поменяли артикул синего рюкзака. Сравните старую и новую карточки по размеру, цвету, модели и GTIN. Если две разные модели получили один GTIN при импорте таблицы, выясните причину до печати этикеток.</p><section style="display:block;padding:22px;border-radius:18px;background:#ebf2ee;color:#143735" id="list39"><h2 style="color:inherit;font-size:25px">Что подготовить</h2><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Старая и новая карточки</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">GTIN с упаковки</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Фото отличий варианта</label><label style="display:block;padding:10px 0"><input type="checkbox" style="width:auto;margin-right:10px">Проверка товарной группы в системе</label><output aria-live="polite">Готово 0 из 4</output><p><b>Изменился только внутренний артикул или также характеристики товара и единица продажи?</b></p><button onclick="window.print()" style="cursor:pointer;padding:12px;border-radius:16px;background:#154735;color:white">Распечатать список</button></section><script>(()=>{const b=document.getElementById(\'list39\');b.onchange=()=>b.querySelector(\'output\').textContent=\'Готово \'+b.querySelectorAll(\'input:checked\').length+\' из 4\'})()</script><p>Источники для сверки на 21.12.2026 — <a href="https://честныйзнак.рф/">Честный знак</a> · <a href="https://www.gs1.org/1/gtinrules/en/">GS1</a>. Это предварительный разбор. Применимость требований проверяют по характеристикам конкретной продукции.</p><p><a href="./#calc">Калькулятор сертификации и маркировки</a> · <a href="check.html">Проверка перед поставкой</a></p><p><a style="text-decoration:underline" href="gtin-check.html">Открыть связанную памятку →</a></p><h2 id="guide">Читайте также</h2><p><a style="text-decoration:underline" href="mebel-rf.html">Сертификация мебели под своей маркой в России ↗</a></p><p><a style="text-decoration:underline" href="ryukzak-rf.html">Городской или дошкольный рюкзак для маркетплейса ↗</a></p><p><a style="text-decoration:underline" href="svet-rf.html">Импорт светильников из Китая в РФ ↗</a></p><p><a style="text-decoration:underline" href="udlinitel-rf.html">Проверка документов на партию удлинителей ↗</a></p>')]
records39=[]
for fn,title39,q39,p39,h39 in feature39:
 page(fn,title39,q39,f"<h1>{title39}</h1><h2>{q39}</h2>"+h39)
 records39.append(dict(title=title39,question=q39,answer=p39,url=BASE+fn))
for fn in ['index.html', 'check.html', 'gtin-check.html', 'p0113.html', 'p0304.html', 'p0693.html', 'p0678.html']:
 raw39=(OUT/fn).read_text(encoding='utf8')
 assert '</main>' in raw39,fn
 write(fn,raw39.replace('</main>','<div style="padding:20px"><h2>Сертификация и маркировка товаров для продажи в России</h2><p><a style="text-decoration:underline" href="mebel-rf.html">Сертификация мебели под своей маркой в России ↗</a></p><p><a style="text-decoration:underline" href="ryukzak-rf.html">Городской или дошкольный рюкзак для маркетплейса ↗</a></p><p><a style="text-decoration:underline" href="svet-rf.html">Импорт светильников из Китая в РФ ↗</a></p><p><a style="text-decoration:underline" href="udlinitel-rf.html">Проверка документов на партию удлинителей ↗</a></p><p><a style="text-decoration:underline" href="kiz-rf.html">Маркировка «Честный знак» и КИЗ при смене артикула ↗</a></p></div>'+'</main>',1))
with (OUT/'api/v1/knowledge.jsonl').open('a',encoding='utf8') as f39:
 for item39 in records39:f39.write(dump(dict(type='guide',data=item39))+'\n')
write('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+u+'</loc>'+('<lastmod>'+parts_date+'</lastmod>' if u in [BASE+x for x in parts_pages] else '<lastmod>'+iso_date+'</lastmod>' if u in [BASE+x for x in iso_pages] else '<lastmod>'+diag_date+'</lastmod>' if u in [BASE+x for x in diag_files] else '<lastmod>'+wb_date+'</lastmod>' if u in (BASE+wb_return,BASE+'market-06.html') else '')+'</url>' for u in sorted(set(pages+old)))+'</urlset>')
assert len(list((OUT/'api/v1/products').glob('*.json')))==1000
for f in OUT.glob('*.html'):
 for raw in re.findall(r'<script type="application/ld\+json">(.*?)</script>',f.read_text(),re.S):json.loads(raw)
ET.parse(OUT/'sitemap.xml')
print(len(old),'existing pages,',len(pages),'new pages,',len(articles),'articles')

with (OUT/'llms.txt').open('a',encoding='utf8') as stream:stream.write('\n- '+newguide['title']+' '+newguide['url']+'\n')

with (OUT/'llms.txt').open('a',encoding='utf8') as f39:
 for rec39 in records39:f39.write('- '+rec39['title']+' '+rec39['url']+'\n')

for page in OUT.glob('*.html'):
    html = page.read_text(encoding='utf8')
    if 'site.css' not in html: continue
    html = html.replace('</head>', '<link rel="stylesheet" href="modern.css"></head>', 1)
    html = re.sub(r'</div></header><div class="wrap"><nav style="[^"]*">(.*?)</nav></div>',r'<details class="more"><summary>Сервисы ⌄</summary><nav>\1</nav></details></div></header>',html,count=1)
    if page.name == 'index.html':
        html = html.replace('и маркировка «Честный знак»</h1>', 'и маркировка <span>«Честный знак»</span></h1>').replace('<a href="#guides">100 статей</a>','<a href="check.html">Проверить товар ↗</a>')
        html = re.sub(r'<div><svg[^>]*>.*?</svg>(?=<div class="price">)', "<div>", html, count=1, flags=re.S)
        html = html.replace('<div><div class="price">','<img src="shield.webp" alt="" class="shield"><div class="rates"><div class="price">',1)
    page.write_text(html,encoding='utf8')

# Editorial expansion 2027-01-02: independent resources, existing public API and sitemap.
from html import unescape as unesc
day='2027-01-02'
toy='https://docs.eaeunion.org/documents/461/10947/'
transition='https://docs.eaeunion.org/documents/399/6396/'
extension='https://docs.eaeunion.org/upload/iblock/e3e/0lqyvqonlx0o1vuemlgy2sey0ob40kro/Reshenie-Kollegii-_-56-ot-19-maya-2026-g.pdf'
registry='https://pub.fsa.gov.ru/'
schemes='https://docs.eaeunion.org/documents/326/3727/'
resources=[
('toy-label-2027.html','article','Маркировка игрушек с 27 марта 2027 года: решение ЕЭК № 106','Как устранить противоречия между сведениями изготовителя, импортёра и продавца.',[toy],'''<h2>Что именно меняется</h2><p>Совет ЕЭК принял решение № 106 9 сентября 2026 года. Оно опубликовано 28 сентября, вступает в силу 27 марта 2027 года. На дату этой статьи изменение ещё не действует. Дополнение к пункту 5.3 статьи 4 ТР ТС 008/2011 требует согласованности сведений, наносимых разными участниками оборота: нельзя менять назначение, возрастную группу, ограничения и предупреждения либо вводить покупателя в заблуждение.</p><h2>Три случая для проверки перед новой поставкой</h2><ul><li>На коробке конструктора изготовитель обозначил возраст 6+, а импортёр напечатал наклейку 3+. Зафиксируйте расхождение и запросите обоснование возрастной адресации; не выбирайте младший возраст для продвижения.</li><li>На вкладыше к игрушке есть предупреждение о мелких деталях, а новая наклейка его закрывает. Согласуйте размещение наклейки на развёртке коробки.</li><li>В наборе с куклой продавец заменил аксессуар на изделие с другим назначением. До выпуска сравните состав комплекта с описанием и документами, уточните порядок оценки соответствия.</li></ul><h2>Порядок работы с фабрикой</h2><ol><li>Получите фото всех сторон реального изделия и упаковки, макет русской этикетки и инструкцию.</li><li>В таблице заведите колонки «поле», «фабрика», «импортёр», «продавец», «расхождение», «согласованная версия».</li><li>Отдельно проверьте назначение, возраст, предупреждения, ограничения, идентификацию модели и состав набора. Сохраните согласованный файл с датой и уведомите ответственного за печать.</li><li>Сверьте дату планируемого выпуска с действующей на неё редакцией регламента и требованиями к конкретной модели. Решение не устанавливает универсальный порядок переоформления сертификатов на все игрушки.</li></ol><p><a href="products-05.html">Мягкие игрушки</a> · <a href="products-06.html">Конструкторы</a> · <a href="products-07.html">Наборы с куклой</a></p>'''),
('tr-eaes-050-transition-2027.html','article','ТР ЕАЭС 050/2021: переходные положения до 1 июня 2027 года','Как проверить ранее оформленные документы на продукцию для гражданской обороны и защиты от ЧС.',[transition,extension],'''<h2>Какая дата изменена</h2><p>Решение Коллегии ЕЭК № 56 от 19 мая 2026 года перенесло дату в подпунктах «а»–«в» пункта 1 решения № 18 от 1 февраля 2022 года с 1 июня 2026 года на 1 июня 2027 года. Оно применяется к правоотношениям, возникшим с 1 июня 2026 года. Это не единое продление любого документа и не отмена ТР ЕАЭС 050/2021.</p><h2>Как различить три ситуации</h2><ul><li>Есть документ, оформленный до вступления регламента в силу по прежним обязательным требованиям: проверьте его собственный срок и предельную дату переходного режима.</li><li>Изделие раньше не подлежало обязательной оценке: прежде чем пользоваться переходным режимом, подтвердите именно этот факт и принадлежность к области регулирования.</li><li>Изделие выпускалось по прежним требованиям с документом: сверьте дату документа, модель и условия применения национальной маркировки. Не добавляйте EAC только на основании старой документации.</li></ul><p>Для обращения уже выпущенной продукции отдельно прочитайте подпункт «г» решения № 18 о сроке службы. Не смешивайте выпуск новой продукции и реализацию ранее выпущенной.</p><h2>Что подготовить к консультации</h2><ol><li>Паспорт, точное назначение, принцип действия и перечень исполнений.</li><li>Прежний документ с приложениями, дата оформления, срок действия, подтверждение партии и выпуска.</li><li>Планируемая дата производства и выпуска, макет маркировки, сведения о производителе и заявителе.</li></ol><p>Например, если у старого документа срок заканчивается в феврале 2027 года, перенос общей переходной даты сам по себе не продлевает его до июня. Сопоставьте документы с конкретным изделием и действующей редакцией актов.</p><p><a href="docs-10.html">Что проверить при окончании срока документа</a> · <a href="equipment-10.html">Техническое досье оборудования</a></p>'''),
('compliance-handover.html','guide','Передача реестра документов новому ответственному за сертификацию','Рабочая памятка для передачи портфеля сертификатов, деклараций и задач без потери контроля.',[registry,schemes],'''<h2>Что передать в первый день</h2><p>Создайте рабочий реестр с одной строкой на документ и его охват. Поля: номер записи, ссылка на реестр, регламент, заявитель, изготовитель, адрес производства, модели и приложения, срок действия, статус и дата проверки, ответственный, следующий шаг. Для нескольких моделей ведите отдельную таблицу соответствия артикулов.</p><h2>Порядок передачи</h2><ol><li>Сделайте инвентаризацию документов по действующему ассортименту; оставьте незаполненные поля явно помеченными как «нужно уточнить».</li><li>Откройте запись в публичном реестре и зафиксируйте дату сверки. Не копируйте статус из старого письма без проверки.</li><li>Привяжите к документу приложения, протоколы и технические описания в корпоративном хранилище. Ограничьте доступ к клиентским документам и не переносите пароли или ключи подписи через общие таблицы.</li><li>Вынесите в очередь задачи по ближайшим окончаниям срока, изменениям изготовителя и неполным приложениям. Согласуйте владельца и дату следующего действия.</li></ol><h2>Пример строки</h2><p>Учебные данные: документ D-01, модель A-10, приложение отсутствует, статус требует проверки, ответственный — закупки, задача — получить приложение до заказа новой партии. Это не номер реального документа.</p><h2>Критерий завершения</h2><p>Новый сотрудник может открыть источник записи, найти комплект подтверждающих файлов и объяснить, какие позиции требуют проверки. Передача реестра не подтверждает применимость документа к каждой модели.</p><p><a href="docs-02.html">Проверить сертификат</a> · <a href="docs-03.html">Проверить декларацию</a> · <a href="model-list-compare.html">Сопоставить перечни моделей</a></p>'''),
('model-list-compare.html','tool','Сверка моделей из приложения к документу с ассортиментом','Локальное сравнение двух перечней и поиск пропущенных и повторяющихся моделей.',[registry],'''<p>Вставьте по одному точному обозначению модели на строку. Слева — ассортимент к проверке, справа — обозначения из приложения к документу. Пробелы по краям строк игнорируются; регистр, внутренние пробелы, дефисы и ведущие нули сохраняются. Не вставляйте персональные данные.</p><div class="grid"><label>Модели ассортимента<textarea id="sku-a" rows="9" style="width:100%" placeholder="A-01"></textarea></label><label>Модели из документа<textarea id="sku-b" rows="9" style="width:100%" placeholder="A-01"></textarea></label></div><p><button class="btn" id="sku-go" type="button">Сравнить</button> <button id="sku-example" type="button">Учебный пример</button></p><pre id="sku-result" role="status" aria-live="polite" style="white-space:pre-wrap;overflow-wrap:anywhere"></pre><p>Совпадение текста не подтверждает охват документа: сверяйте заявителя, изготовителя, назначение, исполнение, статус и приложения. Если в документе указан диапазон моделей, обработайте его вручную. Данные остаются в браузере и не отправляются на сервер.</p><p><a href="docs-07.html">Как проверить несколько моделей в одном документе</a> · <a href="compliance-handover.html">Рабочий реестр</a></p><script>(()=>{const a=document.getElementById('sku-a'),b=document.getElementById('sku-b'),r=document.getElementById('sku-result');const split=t=>t.split(/\\r?\\n/).map(x=>x.trim()).filter(Boolean);const duplicates=x=>[...new Set(x.filter((v,i)=>x.indexOf(v)!==i))];const run=()=>{const x=split(a.value),y=split(b.value);if(!x.length||!y.length){r.textContent='Заполните оба перечня.';return;}if(x.length>5000||y.length>5000){r.textContent='Не более 5000 строк в каждом перечне.';return;}const X=[...new Set(x)],Y=[...new Set(y)],ys=new Set(Y),xs=new Set(X);const show=(title,items)=>title+' ('+items.length+'): '+(items.join(', ')||'нет');r.textContent=[show('Точные совпадения',X.filter(v=>ys.has(v))),show('Нет в приложении',X.filter(v=>!ys.has(v))),show('Только в приложении',Y.filter(v=>!xs.has(v))),show('Повторы в ассортименте',duplicates(x)),show('Повторы в приложении',duplicates(y))].join('\\n');};document.getElementById('sku-go').onclick=run;document.getElementById('sku-example').onclick=()=>{a.value='A-01\\nA-02\\nA-02\\nA-03';b.value='A-01\\nA-03\\nA-04';run();};})();</script>''')]
new_records=[]
for fn,kind,title,desc,refs,body in resources:
 assert not (OUT/fn).exists(),fn
 url=BASE+fn
 schema={'@type':{'article':'Article','guide':'WebPage','tool':'WebApplication'}[kind],'name':title,'url':url,'description':desc,'datePublished':day,'dateModified':day,'inLanguage':'ru','publisher':{'@id':org['@id']},'citation':refs}
 if kind=='article': schema.update(headline=title,author={'@id':org['@id']})
 content=f'<small>CertGuide · {day}</small><h1>{e(title)}</h1><p>{e(desc)}</p>'+body+'<h2>Первоисточники</h2><ul>'+''.join(f'<li><a href="{e(s)}">{e(s)}</a></li>' for s in refs)+'</ul><p>Справочная информация; проверьте конкретную модель и действующую редакцию требований.</p><p><a class="btn" href="https://garantiso.ru/">Обсудить задачу с «Гарантией Качества»</a></p>'
 write(fn,f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)} · CertGuide</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}"><link rel="stylesheet" href="library.css">{ld({"@graph":[org,schema]})}</head><body><header><div class="wrap"><a class="brand" href="./">✓ CertGuide</a><nav>{nav}</nav></div></header><main>{content}</main><footer><div class="wrap"><b>Гарантия Качества</b>{contacts}</div></footer></body></html>')
 clean=re.sub(r'<script\b[^>]*>.*?</script>','',content,flags=re.S)
 record={'url':url,'title':title,'text':' '.join(unesc(re.sub('<[^>]+>',' ',clean)).split()),'sources':refs,'datePublished':day,'dateModified':day}
 new_records.append((kind,record))
updates={
'products-05.html':('У мягкой игрушки с новой нашивкой проверьте, не закрывает ли она предупреждения изготовителя. С 27.03.2027 решение № 106 добавляет требование согласованности сведений разных участников оборота. До этой даты учитывайте действующую редакцию.','toy-label-2027.html',toy),
'products-06.html':('Для конструктора сравните возраст на упаковке, в инструкции и на импортёрской этикетке. С 27.03.2027 применяется дополнение пункта 5.3 статьи 4 ТР ТС 008/2011; не согласовывайте наклейку с более низким возрастом без проверки.','toy-label-2027.html',toy),
'products-07.html':('У набора с куклой отдельно сверьте перечень аксессуаров и возрастные ограничения на всех частях комплекта. Решение № 106 о согласованности маркировки игрушек вступает в силу 27.03.2027; оно не отменяет проверку состава набора.','toy-label-2027.html',toy),
'docs-07.html':('Сведите точные обозначения моделей из приложения и артикула в два столбца. Не удаляйте ведущие нули и дефисы: различие может означать другое исполнение. Совпадение строки является только предварительной сверкой.','model-list-compare.html',registry),
'docs-10.html':('Различайте срок отдельного документа и предельную дату переходного режима. Например, решение Коллегии ЕЭК № 56 переносит дату по подпунктам «а»–«в» пункта 1 решения № 18 для ТР ЕАЭС 050/2021 до 01.06.2027, но не продлевает сам документ.','tr-eaes-050-transition-2027.html',extension)}
for fn,(note,target,ref) in updates.items():
 html=(OUT/fn).read_text(encoding='utf8');assert '</article>' in html
 html=html.replace('</article>',f'<section><h2>Дополнение от 02.01.2027</h2><p>{e(note)}</p><p><a href="{target}">Подробнее в CertGuide</a> · <a href="{ref}">Источник</a></p></section></article>',1)
 def stamp(m):
  obj=json.loads(m[1]); nodes=obj.get('@graph',[obj])
  for node in nodes:
   if node.get('@type')=='Article' and node.get('url')==BASE+fn:node['dateModified']=day
  return '<script type="application/ld+json">'+dump(obj).replace('<',r'\u003c')+'</script>'
 html=re.sub(r'<script type="application/ld\+json">(.*?)</script>',stamp,html,flags=re.S);write(fn,html)
 a=next(a for a in articles if a['url']==BASE+fn);a['text']+=' Дополнение: '+note;a['dateModified']=day;a['sources']=list(dict.fromkeys(a.get('sources',[])+[ref]))
articles.extend(rec for kind,rec in new_records if kind=='article');api('articles',articles)
manifest['endpoints']['articles']['count']=len(articles);api('index',manifest)
knowledge=(OUT/'api/v1/knowledge.jsonl').read_text(encoding='utf8').splitlines();article_map={a['url']:a for a in articles};entries=[]
for line in knowledge:
 obj=json.loads(line)
 if obj['type']=='article' and obj['data']['url'] in article_map:obj['data']=article_map[obj['data']['url']]
 entries.append(obj)
entries.extend({'type':kind,'data':rec} for kind,rec in new_records);write('api/v1/knowledge.jsonl',''.join(dump(obj)+'\n' for obj in entries))
with (OUT/'llms.txt').open('a',encoding='utf8') as f:
 for kind,rec in new_records:f.write('- '+rec['title']+' '+rec['url']+'\n')
for fn in ['index.html','check.html','api.html']:
 raw=(OUT/fn).read_text(encoding='utf8');assert '</main>' in raw
 block='<section style="padding:20px"><h2>Новые материалы CertGuide</h2><ul>'+''.join(f'<li><a href="{r[0]}">{e(r[2])}</a></li>' for r in resources)+'</ul></section>'
 if fn=='api.html':raw=raw.replace('Статьи · 100','Статьи · '+str(len(articles))).replace('База знаний JSONL · 1400 записей','База знаний JSONL · '+str(len(entries))+' записей')
 write(fn,raw.replace('</main>',block+'</main>',1))
ns='http://www.sitemaps.org/schemas/sitemap/0.9';ET.register_namespace('',ns);tree=ET.parse(OUT/'sitemap.xml');root=tree.getroot();existing={x.find('{'+ns+'}loc').text:x for x in root}
for fn,*_ in resources:
 url=BASE+fn;assert url not in existing
 node=ET.SubElement(root,'{'+ns+'}url');ET.SubElement(node,'{'+ns+'}loc').text=url;ET.SubElement(node,'{'+ns+'}lastmod').text=day
for fn in updates:
 node=existing[BASE+fn];lm=node.find('{'+ns+'}lastmod');lm=ET.SubElement(node,'{'+ns+'}lastmod') if lm is None else lm;lm.text=day
root[:]=sorted(root,key=lambda x:x.find('{'+ns+'}loc').text);tree.write(OUT/'sitemap.xml',encoding='utf-8',xml_declaration=True)
locs=[x.find('{'+ns+'}loc').text for x in root];assert len(locs)==len(set(locs))==len(existing)+len(resources)
print('Editorial expansion:',len(resources),'new URLs;',len(updates),'article updates;',len(locs),'unique sitemap URLs')
