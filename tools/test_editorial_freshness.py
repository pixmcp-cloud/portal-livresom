import unittest
from datetime import datetime
from tools.editorial_freshness import eligible,clean_bm,sitemap,latest_date,refresh_home
import xml.etree.ElementTree as ET
class Fresh(unittest.TestCase):
 def test_boundary(self):
  now=datetime.fromisoformat('2026-12-16T12:00:00-03:00')
  def r(d,h,s):return dict(data=d,hora=h,slug=s,titulo=s)
  rows=[r('2026-12-14','11:59','old'),r('2026-12-14','12:00','edge'),r('2026-12-16','12:01','future'),r('2026-12-16','11:00','now'),r('2026-12-16',None,'unknown')]
  self.assertEqual([x[1]['slug'] for x in eligible(rows,now)],['now','edge'])
  self.assertEqual(latest_date(rows,now),'16/12/2026')
  self.assertEqual(len(ET.fromstring(sitemap(rows,now))),2)
 def test_duplicate(self):
  a='<article class="bm-card" data-slug="a"><p>A</p></article>\n'
  b='<article class="bm-card" data-slug="b"><p>B</p></article>\n'
  self.assertEqual(clean_bm(a+b+a),a+b)
  self.assertEqual(clean_bm(a+b),a+b)
 def test_home_only_latest_eligible_and_escaped(self):
  now=datetime.fromisoformat('2026-12-16T19:00:00-03:00')
  def r(s,h,**kw):return dict(data='2026-12-16',hora=h,slug=s,titulo=s,**kw)
  rows=[r('pin','18:30',fixado=True),r('future','19:01'),r('lower','18:59',ordem=10),dict(r('latest','18:59',ordem=11,imagem='capa.webp',img_alt='Foto "A"'),titulo='Capa <hoje>'),r('untimed',None)]
  marker='<!-- GERADOR:INICIO:MANCHETE -->\n<article class="headline">Antigo</article>\n<!-- GERADOR:FIM:MANCHETE -->'
  source='<nav>igual</nav>'+marker+'<span class="breaking-text" id="breaking-text">Antigo</span><section id="arquivo">inalterado</section>'
  fixed=refresh_home(source,rows,now)
  self.assertIn('/noticias/latest.html',fixed)
  self.assertIn('Capa &lt;hoje&gt;',fixed)
  self.assertIn('alt="Foto &quot;A&quot;"',fixed)
  self.assertNotIn('Antigo',fixed)
  self.assertIn('id="breaking-text">Capa &lt;hoje&gt;</span>',fixed)
  self.assertNotIn('/noticias/pin.html',fixed)
  self.assertNotIn('/noticias/future.html',fixed)
  self.assertTrue(fixed.startswith('<nav>igual</nav>'))
  self.assertTrue(fixed.endswith('<section id="arquivo">inalterado</section>'))
  self.assertEqual(refresh_home(fixed,rows,now),fixed)
  with self.assertRaises(ValueError):refresh_home(source+marker,rows,now)
if __name__=='__main__':unittest.main()
