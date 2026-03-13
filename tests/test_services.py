import unittest
from src.services.data_fetcher import DataFetcher
from src.services.report_generator import ReportGenerator

class TestDataFetcher(unittest.TestCase):
    def setUp(self):
        self.data_fetcher = DataFetcher()

    def test_fetch_data(self):
        result = self.data_fetcher.fetch_data("AAPL")
        self.assertIsNotNone(result)
        self.assertIn("AAPL", result)

class TestReportGenerator(unittest.TestCase):
    def setUp(self):
        self.report_generator = ReportGenerator()

    def test_generate_report(self):
        data = {"AAPL": {"price": 150, "volume": 1000000}}
        report = self.report_generator.generate_report(data)
        self.assertIn("AAPL", report)
        self.assertIn("price", report["AAPL"])
        self.assertIn("volume", report["AAPL"])

if __name__ == '__main__':
    unittest.main()