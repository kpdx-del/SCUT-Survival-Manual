"""Assemble the existing handbook HTML from editable chapter files."""
from pathlib import Path
from urllib.parse import unquote,urlsplit
from lxml import html
import json,re

base=Path(__file__).resolve().parents[1]
manifest=json.loads((base/'book/manifest.json').read_text(encoding='utf-8'))
page=(base/'book/template.html').read_text(encoding='utf-8')
for item in manifest:
 token='<!--CHAPTER:'+item['file']+'-->'
 assert page.count(token)==1,token
 page=page.replace(token,(base/'book/chapters'/item['file']).read_text(encoding='utf-8'))
assert '<!--CHAPTER:' not in page
root=html.fromstring(page)
ids=root.xpath('//*[@id]/@id')
assert len(ids)==len(set(ids)),'Duplicate section ID'
for link in root.xpath('//a/@href|//img/@src'):
 if link.startswith('#'):assert link[1:] in ids,link
 elif not urlsplit(link).scheme:
  assert (base/'docs'/unquote(urlsplit(link).path)).exists(),link
assert len(root.xpath('//article|//section'))==len(manifest)
(base/'docs/index.html').write_text(page,encoding='utf-8')

# Generate a Chinese reading edition that GitHub can render directly.
def inline(el):
 text=el.text or ''
 for child in el:
  if child.tag=='a':text+='['+inline(child)+']('+child.get('href','')+')'
  elif child.tag in ('b','strong'):text+='**'+inline(child)+'**'
  elif child.tag=='br':text+='  \n'
  else:text+=inline(child)
  text+=child.tail or ''
 return text.strip()

def markdown(el):
 tag=el.tag
 if tag in ('h2','h3','h4'):return '#' * int(tag[1])+' '+inline(el)+'\n\n'
 if tag in ('p','small'):return inline(el)+'\n\n'
 if tag=='blockquote':return '> '+inline(el).replace('\n','\n> ')+'\n\n'
 if tag in ('ul','ol'):
  return '\n'.join((str(i)+'. ' if tag=='ol' else '- ')+inline(li) for i,li in enumerate(el.findall('li'),1))+'\n\n'
 if tag=='table':
  rows=[[inline(c).replace('|','\\|') for c in row] for row in el.xpath('.//tr')]
  return '| '+' | '.join(rows[0])+' |\n| '+' | '.join(['---']*len(rows[0]))+' |\n'+''.join('| '+' | '.join(row)+' |\n' for row in rows[1:])+'\n'
 if tag=='figure':
  im=el.find('img')
  if im is not None:return '!['+im.get('alt','')+'](docs/'+im.get('src')+')\n\n'+inline(el.find('figcaption'))+'\n\n'
  return ''.join(inline(c)+'\n\n' for c in el)
 return ''.join(markdown(c) for c in el)

reading='# 华南理工大学学生生存手册（中文阅读版）\n\n本文件由正文自动生成。修订请从 [章节目录](README.md#章节目录) 打开对应源文件，或 [提交纠错](https://github.com/kpdx-del/SCUT-Survival-Manual/issues)。\n\n'
reading+=''.join(markdown(el) for el in root.xpath('//article|//section'))
(base/'手册.md').write_text(reading,encoding='utf-8')
print(f'Built docs/index.html: {len(manifest)} editable sections; local links checked.')
