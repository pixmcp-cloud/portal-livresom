import unittest,datetime as dt,importlib.util,json,urllib.error
from pathlib import Path
spec=importlib.util.spec_from_file_location('tv',Path(__file__).with_name('atualizar-tv-amesc.py'))
tv=importlib.util.module_from_spec(spec);spec.loader.exec_module(tv)
NOW=dt.datetime(2026,12,13,4,tzinfo=dt.timezone.utc)
CID='UCpnE8J84-4_uw-2MnhG4B4Q'
S=dict(name='Câmara',city='Sombrio',kind='youtube-channel',channel=CID,evidence='https://www.youtube.com/channel/'+CID)
def entry(i,p='2026-12-12T18:00:00Z',c=CID):
    return f'<entry><yt:videoId>{i}</yt:videoId><yt:channelId>{c}</yt:channelId><published>{p}</published><title>Vídeo regional</title></entry>'
def feed(*items,c=CID):
    return ('<feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015"><yt:channelId>'+c+'</yt:channelId>'+''.join(items)+'</feed>').encode()
def mock(u):
    if 'feeds/videos.xml' in u:return feed(entry('abcdefghijk'),entry('abcdefghijk'),entry('abcdefghijl','2026-09-01T00:00:00Z'),entry('abcdefghijm','2027-01-01T00:00:00Z'),entry('abcdefghijn',c='UC'+'X'*22))
    return json.dumps({'type':'video','html':'<iframe src="https://www.youtube.com/embed/abcdefghijk?feature=oembed"></iframe>'}).encode()
OLD=dict(platform='instagram',id='Dg266XXTIcS',title='Acervo',source='Portal LivreSom',city='Sombrio',published='2026-12-11',origin='editorial',embed=False,thumbnail='/images/capa-video-giassi-sombrio.webp')
class Tests(unittest.TestCase):
    def test_channel(self):self.assertEqual(tv.channel(S,mock),CID)
    def test_wrong_channel(self):
        with self.assertRaises(ValueError):tv.channel(dict(S,channel='wrong'),mock)
    def test_wrong_feed(self):
        with self.assertRaises(ValueError):tv.feed(feed(c='UC'+'X'*22),S,CID,NOW)
    def test_root_without_uc(self):
        raw=feed(entry('abcdefghijk')).replace(('<yt:channelId>'+CID+'</yt:channelId>').encode(),('<yt:channelId>'+CID[2:]+'</yt:channelId>').encode(),1)
        self.assertEqual([x['id'] for x in tv.feed(raw,S,CID,NOW)],['abcdefghijk'])
    def test_root_without_uc_wrong_owner(self):
        raw=feed(entry('abcdefghijk',c='UC'+'X'*22)).replace(('<yt:channelId>'+CID+'</yt:channelId>').encode(),('<yt:channelId>'+CID[2:]+'</yt:channelId>').encode(),1)
        self.assertEqual(tv.feed(raw,S,CID,NOW),[])
    def test_age_and_owner(self):self.assertEqual([x['id'] for x in tv.feed(mock('feeds/videos.xml'),S,CID,NOW)],['abcdefghijk','abcdefghijk'])
    def test_embed(self):self.assertEqual(tv.embed('abcdefghijk',mock),(True,True))
    def test_wrong_embed(self):self.assertEqual(tv.embed('abcdefghijl',mock),(None,None))
    def test_dedup(self):
        x=tv.collect({'items':[OLD]},{'sources':[S]},{'items':[]},NOW,mock)
        self.assertEqual(x['new_count'],1);self.assertEqual(len(x['items']),2);self.assertIn(OLD,x['items'])
        y=tv.collect(x,{'sources':[S]},{'items':[]},NOW,mock);self.assertEqual(y['new_count'],0)
    def test_failure(self):
        def fail(_):raise OSError('timeout')
        x=tv.collect({'items':[OLD]},{'sources':[S]},{'items':[]},NOW,fail)
        self.assertEqual(x['items'],[OLD]);self.assertEqual(len(x['source_errors']),1)
    def test_manual(self):
        item=dict(OLD,reviewed=True,source_evidence='https://www.instagram.com/reel/Dg266XXTIcS/')
        x=tv.collect({'items':[]},{'sources':[]},{'items':[item]},NOW,mock)
        self.assertEqual(x['new_count'],1)
    def test_no_review(self):
        with self.assertRaises(ValueError):tv.collect({'items':[]},{'sources':[]},{'items':[OLD]},NOW,mock)
    def test_future(self):
        with self.assertRaises(ValueError):tv.validate(dict(OLD,published='2027-01-01'),NOW)
    def test_unavailable(self):
        def gone(u):raise urllib.error.HTTPError(u,404,'gone',{},None)
        item=dict(OLD,platform='youtube',id='abcdefghijk',embed=True)
        x=tv.collect({'items':[item]},{'sources':[]},{'items':[]},NOW,gone)
        self.assertFalse(x['items'][0]['available']);self.assertFalse(x['items'][0]['embed'])
    def test_capa_sempre(self):
        self.assertEqual(tv.thumbnail(dict(OLD,platform='youtube',id='abcdefghijk')),'/images/capa-video-yt-abcdefghijk.jpg')
        sem=dict(OLD);sem.pop('thumbnail')
        with self.assertRaises(ValueError):tv.thumbnail(sem)
        x=tv.collect({'items':[dict(OLD,platform='youtube',id='abcdefghijk',embed=True)]},{'sources':[]},{'items':[]},NOW,mock)
        self.assertTrue(all(i.get('thumbnail') for i in x['items']))
    def test_priority(self):
        x=tv.collect({'items':[dict(OLD,city='Araranguá',id='another'),OLD]},{'sources':[]},{'items':[]},NOW,mock)
        self.assertEqual(x['items'][0]['city'],'Sombrio')
if __name__=='__main__':unittest.main(verbosity=2)
