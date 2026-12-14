"""PPTX 읽기 전용 추출(zipfile + xml.etree). 슬라이드 순서 = presentation.xml sldIdLst. 본문·표·차트 수치·발표자 노트.
출력: _work/pptx_dump.json, _work/pptx_dump.md"""
import json, posixpath, sys, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
P = Path(sys.argv[1]); W = Path(__file__).resolve().parent
NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main', 'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', 'c': 'http://schemas.openxmlformats.org/drawingml/2006/chart',
      'rel': 'http://schemas.openxmlformats.org/package/2006/relationships'}
z = zipfile.ZipFile(P)
def rels(part):
    rp = posixpath.join(posixpath.dirname(part), '_rels', posixpath.basename(part) + '.rels')
    if rp not in z.namelist(): return {}
    return {e.get('Id'): (e.get('Type').rsplit('/', 1)[-1], posixpath.normpath(posixpath.join(posixpath.dirname(part), e.get('Target'))))
            for e in ET.fromstring(z.read(rp)).findall('rel:Relationship', NS)}
pres = ET.fromstring(z.read('ppt/presentation.xml')); prel = rels('ppt/presentation.xml')
order = [prel[s.get(f"{{{NS['r']}}}id")][1] for s in pres.find('p:sldIdLst', NS)]
def paras(el):
    out = []
    for p in el.iter(f"{{{NS['a']}}}p"):
        t = ''.join(x.text or '' for x in p.iter(f"{{{NS['a']}}}t")).strip()
        if t: out.append(t)
    return out
def chart(part):
    x = ET.fromstring(z.read(part)); res = []
    for ser in x.iter(f"{{{NS['c']}}}ser"):
        name = ' '.join(t.text or '' for t in ser.findall('.//c:tx//c:v', NS))
        cats = [v.text for v in ser.findall('.//c:cat//c:pt/c:v', NS)]
        vals = [v.text for v in ser.findall('.//c:val//c:pt/c:v', NS)] or [v.text for v in ser.findall('.//c:yVal//c:pt/c:v', NS)]
        res.append({'series': name, 'categories': cats, 'values': vals})
    title = paras(x.find('.//c:title', NS)) if x.find('.//c:title', NS) is not None else []
    return {'part': part, 'title': title, 'series': res}
S = []
for i, part in enumerate(order, 1):
    x = ET.fromstring(z.read(part)); rl = rels(part); sp_tree = x.find('.//p:cSld/p:spTree', NS)
    texts, tables, charts, images = [], [], [], []
    for sp in sp_tree.iter(f"{{{NS['p']}}}sp"):
        t = paras(sp)
        if t: texts.append(t)
    for tbl in x.iter(f"{{{NS['a']}}}tbl"):
        tables.append([[' '.join(paras(tc)) for tc in tr.findall('a:tc', NS)] for tr in tbl.findall('a:tr', NS)])
    for gf in x.iter(f"{{{NS['c']}}}chart"):
        rid = gf.get(f"{{{NS['r']}}}id")
        if rid in rl: charts.append(chart(rl[rid][1]))
    for pic in x.iter(f"{{{NS['p']}}}pic"):
        d = pic.find('.//p:cNvPr', NS); images.append({'name': d.get('name'), 'descr': d.get('descr')})
    notes = []
    for typ, tgt in rl.values():
        if typ == 'notesSlide':
            notes = [t for t in paras(ET.fromstring(z.read(tgt))) if not t.isdigit()]
    S.append({'slide': i, 'part': part, 'texts': texts, 'tables': tables, 'charts': charts, 'images': images, 'notes': notes})
json.dump(S, open(W / 'pptx_dump.json', 'w'), ensure_ascii=False, indent=1)
with open(W / 'pptx_dump.md', 'w') as f:
    for s in S:
        f.write(f"\n## Slide {s['slide']}\n")
        for t in s['texts']: f.write('T: ' + ' / '.join(t) + '\n')
        for tb in s['tables']:
            for r in tb: f.write('| ' + ' | '.join(r) + ' |\n')
        for c in s['charts']:
            f.write(f"CHART {c['title']}\n")
            for se in c['series']: f.write(f"  {se['series']}: {list(zip(se['categories'], se['values']))}\n")
        for im in s['images']: f.write(f"IMG {im['name']} {im['descr'] or ''}\n")
        if s['notes']: f.write('NOTES: ' + ' / '.join(s['notes']) + '\n')
print(len(S), 'slides; charts', sum(len(s['charts']) for s in S), 'tables', sum(len(s['tables']) for s in S), 'images', sum(len(s['images']) for s in S))
