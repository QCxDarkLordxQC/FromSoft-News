import unittest
from unittest.mock import patch
import news

class Tests(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(news.identity('https://example.org/a?utm_source=rss'),news.identity('https://example.org/a'))
    def test_dates(self):
        self.assertEqual(news.date_parse('20261230T153000Z').year,2026)
        self.assertIsNone(news.date_parse('not a date'))
    def test_rss(self):
        sample=b'<rss><channel><item><title>New game</title><link>https://example.org/a</link><source>Publisher</source><pubDate>Wed, 30 Dec 2026 12:00:00 GMT</pubDate><description>Announcement</description></item></channel></rss>'
        with patch('news.fetch',return_value=sample):
            items=news.rss('https://news.google.com/rss/search')
        self.assertEqual(items[0]['source'],'Publisher')
        self.assertEqual(items[0]['kind'],'google')
    def test_validation_payload(self):
        a=news.article('Title','https://example.org/a','Source',news.NOW,'en')
        result={'stories':[{'ids':[a['id'],'bad'],'title':'Actualité','summary':'Un article indique @everyone','status':'officiel'}],'ignored':[a['id']]}
        s,ignored=news.validate(result,[a]); self.assertEqual(ignored,[]); self.assertEqual(s[0]['status'],'rapporté')
        payload=news.payload_for({'name':'Sujet'},s[0],[a]); self.assertIn('https://example.org/a',payload['embeds'][0]['description']); self.assertNotIn('@everyone',payload['embeds'][0]['description'])
    def test_webhook(self):
        with patch.dict('os.environ',{'WH':'https://discord.com/api/webhooks/123/abc'}): self.assertTrue(news.webhook_url('WH').endswith('?wait=true'))
        with patch('news.fetch') as f:
            news.send('https://discord.com/api/webhooks/123/abc',{'content':'x'}); self.assertEqual(f.call_args.args[1]['allowed_mentions'],{'parse':[]})

if __name__=='__main__': unittest.main()
