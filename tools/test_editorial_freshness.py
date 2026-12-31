import unittest
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from tools.editorial_freshness import eligible,clean_bm,sitemap,latest_date,prune_news_sitemap,NS,NEWS
import xml.etree.ElementTree as ET
class Fresh(unittest.TestCase):
 def test_boundary(self):
  now=datetime.fromisoformat('2026-12-16T12:00:00-03:00')
  def r(d,h,s):return dict(data=d,hora=h,slug=s,titulo=s)
  rows=[r('2026-12-14','11:59','old'),r('2026-12-14','12:00','edge'),r('2026-12-16','12:01','future'),r('2026-12-16','11:00','now'),r('2026-12-16',None,'unknown')]
  self.assertEqual([x[1]['slug'] for x in eligible(rows,now)],['now','edge'])
  self.assertEqual(latest_date(rows,now),'16/12/2026')
  self.assertEqual(len(ET.fromstring(sitemap(rows,now))),2)
 def test_prune_preserves_recent_metadata_and_is_idempotent(self):
  now=datetime.fromisoformat('2026-12-16T12:00:00-03:00')
  with TemporaryDirectory() as tmp:
   p=Path(tmp)/'sitemap-news.xml'
   root=ET.Element(NS+'urlset')
   def row(slug, date=None):
    u=ET.SubElement(root,NS+'url')
    ET.SubElement(u,NS+'loc').text='https://portal.livresom.com/noticias/'+slug+'.html'
    if date:
     n=ET.SubElement(u,NEWS+'news')
     ET.SubElement(n,NEWS+'publication_date').text=date
     ET.SubElement(n,NEWS+'title').text='Manchete & preservação'
    return u
   row('expired','2026-12-14T11:59:59-03:00')
   edge=row('boundary','2026-12-14T15:00:00+00:00')
   row('in-future','2026-12-16T12:00:01-03:00')
   recent=row('recent','2026-12-16T11:58:00-03:00')
   plain=row('without-news-tags')
   ET.ElementTree(root).write(p,encoding='utf-8')
   self.assertEqual(prune_news_sitemap(p,now),2)
   self.assertEqual([ET.tostring(x).rstrip() for x in ET.parse(p).getroot()],[ET.tostring(x).rstrip() for x in (edge,recent,plain)])
   first=p.read_bytes()
   self.assertEqual(prune_news_sitemap(p,now),0)
   self.assertEqual(p.read_bytes(),first)

 def test_prune_refuses_missing_timezone_without_editing(self):
  now=datetime.fromisoformat('2026-12-16T12:00:00-03:00')
  with TemporaryDirectory() as tmp:
   p=Path(tmp)/'sitemap-news.xml'
   root=ET.Element(NS+'urlset')
   u=ET.SubElement(root,NS+'url')
   n=ET.SubElement(u,NEWS+'news')
   ET.SubElement(n,NEWS+'publication_date').text='2026-12-16T11:00:00'
   ET.ElementTree(root).write(p,encoding='utf-8')
   before=p.read_bytes()
   with self.assertRaises(ValueError):
    prune_news_sitemap(p,now)
   self.assertEqual(p.read_bytes(),before)

 def test_updated_old_article_does_not_rejuvenate(self):
  now=datetime.fromisoformat('2026-12-30T21:00:00-03:00')
  def r(d,h,s):return dict(data=d,hora=h,slug=s,titulo=s,cidade='Sombrio',categoria='Cidade')
  rows=[r('2026-12-30','10:43','antiga-atualizada'),r('2026-12-30','09:00','nova'),r('2026-12-30','11:00','atualizada-recente')]
  with TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'noticias').mkdir()
   (root/'noticias/antiga-atualizada.html').write_text('{"datePublished": "2026-12-10T12:00:00-03:00"}',encoding='utf-8')
   (root/'noticias/nova.html').write_text('{"datePublished": "2026-12-30T09:00:00-03:00"}',encoding='utf-8')
   (root/'noticias/atualizada-recente.html').write_text('{"datePublished": "2026-12-29T08:00:00-03:00"}',encoding='utf-8')
   got=eligible(rows,now,root)
   self.assertEqual([(t.isoformat(),x['slug']) for t,x in got],
    [('2026-12-30T09:00:00-03:00','nova'),('2026-12-29T08:00:00-03:00','atualizada-recente')])
   dates=[u.findtext(NEWS+'news/'+NEWS+'publication_date') for u in ET.fromstring(sitemap(rows,now,root))]
   self.assertEqual(dates,['2026-12-30T09:00:00-03:00','2026-12-29T08:00:00-03:00'])
 def test_duplicate(self):
  a='<article class="bm-card" data-slug="a"><p>A</p></article>\n'
  b='<article class="bm-card" data-slug="b"><p>B</p></article>\n'
  self.assertEqual(clean_bm(a+b+a),a+b)
  self.assertEqual(clean_bm(a+b),a+b)
if __name__=='__main__':unittest.main()
