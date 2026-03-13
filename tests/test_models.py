import unittest
from src.models.grok_client import GrokClient

class TestGrokClient(unittest.TestCase):

    def setUp(self):
        self.grok_client = GrokClient()

    def test_process_query(self):
        query = "What are the latest trends in the stock market?"
        response = self.grok_client.process_query(query)
        self.assertIsNotNone(response)
        self.assertIn("trends", response.lower())

    def test_generate_insights(self):
        data = {"stock_data": [100, 200, 300]}
        insights = self.grok_client.generate_insights(data)
        self.assertIsInstance(insights, dict)
        self.assertIn("summary", insights)

    def test_handle_invalid_query(self):
        query = ""
        with self.assertRaises(ValueError):
            self.grok_client.process_query(query)

if __name__ == '__main__':
    unittest.main()