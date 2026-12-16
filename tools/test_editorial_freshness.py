import unittest
from datetime import datetime
from tools.editorial_freshness import eligible,clean_bm,sitemap,latest_date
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
if __name__=='__main__':unittest.main()
