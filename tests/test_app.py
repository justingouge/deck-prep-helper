import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app, catalog
from app.decks import parse_deck, validate_deck, opening_probability

class StarterTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_import_both_formats(self):
        named = parse_deck('Main\n3 Blue-Eyes White Dragon\nSide\n1 Dark Magician', catalog())
        ydk = parse_deck('#created by test\n#main\n89631139\n89631139\n89631139\n#extra\n!side\n46986414', catalog())
        self.assertEqual(named, ydk)

    def test_unknown_and_empty(self):
        for text in ('Main', '3 Missing Card', '0 Dark Magician', '!unknown'):
            with self.assertRaises(ValueError):
                parse_deck(text, catalog())

    def test_duplicates_across_sections(self):
        entries = parse_deck('3 Dark Magician\nSide\n1 Dark Magician', catalog())
        self.assertTrue(any('four' in issue or '4 copies' in issue for issue in validate_deck(entries)['issues']))

    def test_probability(self):
        self.assertAlmostEqual(opening_probability(40, 3, 5, 1), 0.3375506072874494)
        self.assertEqual(opening_probability(40, 0, 5, 1), 0)
        self.assertEqual(opening_probability(40, 40, 5, 1), 1)
        self.assertEqual(opening_probability(40, 3, 5, 6), 0)

    def test_routes_and_errors(self):
        self.assertEqual(self.client.get('/').status_code, 200)
        self.assertEqual(self.client.get('/static/app.js').status_code, 200)
        self.assertEqual(self.client.post('/api/analyze', json={'text':'missing'}).status_code, 422)
        result = self.client.post('/api/probability', json={'text':'3 Dark Magician', 'target_ids':[46986414], 'hand_size':5})
        self.assertEqual(result.status_code, 422)

    def test_chat_configuration_and_provider(self):
        request = {'text':'3 Dark Magician', 'messages':[{'role':'user','content':'Explain this deck'}]}
        with patch.dict('os.environ', {'LLM_MODEL':''}):
            self.assertEqual(self.client.post('/api/chat', json=request).status_code, 503)
        from unittest.mock import AsyncMock
        import httpx
        response = httpx.Response(200, json={'choices':[{'message':{'content':'Test answer'}}]}, request=httpx.Request('POST', 'http://localhost'))
        with patch.dict('os.environ', {'LLM_MODEL':'test', 'ALL_PROXY':'', 'HTTPS_PROXY':'', 'HTTP_PROXY':''}, clear=True), patch('httpx.AsyncClient.post', new_callable=AsyncMock, return_value=response):
            self.assertEqual(self.client.post('/api/chat', json=request).json()['answer'], 'Test answer')

if __name__ == '__main__':
    unittest.main()
