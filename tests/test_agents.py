import unittest
from src.agents.research_agent import ResearchAgent
from src.agents.analysis_agent import AnalysisAgent

class TestAgents(unittest.TestCase):

    def setUp(self):
        self.research_agent = ResearchAgent()
        self.analysis_agent = AnalysisAgent()

    def test_research_agent_initialization(self):
        self.assertIsInstance(self.research_agent, ResearchAgent)

    def test_analysis_agent_initialization(self):
        self.assertIsInstance(self.analysis_agent, AnalysisAgent)

    def test_research_process(self):
        query = "Analyze the financial performance of Company X"
        result = self.research_agent.execute_research(query)
        self.assertIsNotNone(result)
        self.assertIn("Company X", result)

    def test_analysis_process(self):
        data = {"Company X": {"revenue": 100, "profit": 20}}
        report = self.analysis_agent.analyze_data(data)
        self.assertIsNotNone(report)
        self.assertIn("Company X", report)

if __name__ == '__main__':
    unittest.main()