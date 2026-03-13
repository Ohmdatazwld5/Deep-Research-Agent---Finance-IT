"""
Comprehensive Test Suite for Financial Research Agent
Tests all query types and system capabilities as per project requirements
"""

import json
import time
from datetime import datetime
from src.services.qwen_rag_service import get_qwen_rag_service
from pathlib import Path


class ComprehensiveTestSuite:
    """Test suite for validating financial research agent"""
    
    def __init__(self):
        self.service = get_qwen_rag_service()
        self.results = []
        self.test_start_time = None
        
    def log_test(self, test_name, query, result, category, expected_aspects=None):
        """Log test result"""
        test_result = {
            "timestamp": datetime.now().isoformat(),
            "test_name": test_name,
            "category": category,
            "query": query,
            "success": result.get("success", False),
            "response_preview": result.get("response", "")[:200] if result.get("response") else "",
            "documents_found": result.get("documents_found", 0),
            "confidence": result.get("reflection", {}).get("confidence_score", 0) if result.get("reflection") else 0,
            "expected_aspects": expected_aspects or []
        }
        self.results.append(test_result)
        return test_result
    
    def print_test_header(self, title):
        """Print test section header"""
        print("\n" + "="*80)
        print(f"  {title}")
        print("="*80)
    
    def print_test_result(self, test_name, result):
        """Print individual test result"""
        success = result.get("success", False)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"\n{status} - {test_name}")
        print(f"   Query: {result.get('query', 'N/A')[:70]}")
        print(f"   Documents: {result.get('documents_found', 0)}")
        if result.get('reflection'):
            conf = result['reflection'].get('confidence_score', 0)
            print(f"   Confidence: {conf:.0%}")
        if result.get('response'):
            print(f"   Answer: {result['response'][:150]}...")
    
    # ==================== CATEGORY 1: OPEN-ENDED ANALYSIS ====================
    
    def test_open_ended_analysis(self):
        """Test 1: Open-ended financial research queries"""
        self.print_test_header("CATEGORY 1: OPEN-ENDED FINANCIAL RESEARCH")
        
        queries = [
            {
                "name": "Semiconductor Industry Analysis",
                "query": "Analyze the current state of semiconductor companies in India",
                "expected": ["market overview", "major companies", "growth trends", "competitive landscape"]
            },
            {
                "name": "Pharma R&D Trends",
                "query": "What are the emerging trends in pharmaceutical R&D spending?",
                "expected": ["R&D investment", "drug development", "innovation trends", "market opportunities"]
            },
            {
                "name": "IT Services Market Analysis",
                "query": "Comprehensive overview of Indian IT services sector in 2024-2025",
                "expected": ["market size", "key players", "growth drivers", "challenges"]
            }
        ]
        
        for q in queries:
            print(f"\n▶ Testing: {q['name']}")
            result = self.service.query(q['query'], enable_agentic=True)
            self.log_test(q['name'], q['query'], result, "Open-Ended Analysis", q['expected'])
            self.print_test_result(q['name'], result)
    
    # ==================== CATEGORY 2: COMPANY-SPECIFIC ANALYSIS ====================
    
    def test_company_analysis(self):
        """Test 2: Company-specific deep analysis"""
        self.print_test_header("CATEGORY 2: COMPANY-SPECIFIC DEEP ANALYSIS")
        
        queries = [
            {
                "name": "TCS Financial Health",
                "query": "Analyze TCS financial health, revenue trends, and competitive positioning",
                "expected": ["revenue", "profitability", "market share", "growth rate"]
            },
            {
                "name": "Infosys Performance",
                "query": "What is Infosys's current financial performance and market outlook?",
                "expected": ["financial metrics", "EBITDA", "margin analysis", "future prospects"]
            },
            {
                "name": "Pharma Company Analysis",
                "query": "Comprehensive analysis of major Indian pharmaceutical company: financials, pipelines, market position",
                "expected": ["revenue", "drug pipeline", "regulatory status", "competitive advantage"]
            }
        ]
        
        for q in queries:
            print(f"\n▶ Testing: {q['name']}")
            result = self.service.query(q['query'], enable_agentic=True)
            self.log_test(q['name'], q['query'], result, "Company Analysis", q['expected'])
            self.print_test_result(q['name'], result)
    
    # ==================== CATEGORY 3: COMPARATIVE STUDIES ====================
    
    def test_comparative_analysis(self):
        """Test 3: Comparative analysis across companies"""
        self.print_test_header("CATEGORY 3: COMPARATIVE STUDIES")
        
        queries = [
            {
                "name": "IT Services Comparison",
                "query": "Compare the financial health and growth prospects of TCS, Infosys, and Wipro",
                "expected": ["comparison metrics", "profitability ratios", "growth rates", "competitive advantages"]
            },
            {
                "name": "Pharma Company Comparison",
                "query": "Compare revenue, profitability, and market share of top 3 Indian pharmaceutical companies",
                "expected": ["financial comparison", "market position", "strengths/weaknesses", "future outlook"]
            },
            {
                "name": "Sector Performance",
                "query": "How do IT services and pharmaceutical sectors compare in terms of growth and profitability?",
                "expected": ["sector comparison", "growth trends", "profitability metrics", "investment outlook"]
            }
        ]
        
        for q in queries:
            print(f"\n▶ Testing: {q['name']}")
            result = self.service.query(q['query'], enable_agentic=True)
            self.log_test(q['name'], q['query'], result, "Comparative Analysis", q['expected'])
            self.print_test_result(q['name'], result)
    
    # ==================== CATEGORY 4: TREND ANALYSIS ====================
    
    def test_trend_analysis(self):
        """Test 4: Emerging trends and market dynamics"""
        self.print_test_header("CATEGORY 4: TREND ANALYSIS & MARKET DYNAMICS")
        
        queries = [
            {
                "name": "AI Impact on IT Services",
                "query": "Research the impact of artificial intelligence and automation on Indian IT services sector",
                "expected": ["AI adoption", "automation trends", "skill requirements", "market implications"]
            },
            {
                "name": "Pharma Innovation Trends",
                "query": "What are the latest trends in pharmaceutical innovation and drug development?",
                "expected": ["innovation areas", "technology trends", "investment focus", "future direction"]
            },
            {
                "name": "Market Consolidation",
                "query": "Analyze M&A trends and consolidation activities in IT and pharmaceutical sectors",
                "expected": ["merger trends", "acquisition activities", "strategic moves", "market impact"]
            }
        ]
        
        for q in queries:
            print(f"\n▶ Testing: {q['name']}")
            result = self.service.query(q['query'], enable_agentic=True)
            self.log_test(q['name'], q['query'], result, "Trend Analysis", q['expected'])
            self.print_test_result(q['name'], result)
    
    # ==================== CATEGORY 5: REGULATORY & POLICY IMPACT ====================
    
    def test_regulatory_impact(self):
        """Test 5: Regulatory and policy impact analysis"""
        self.print_test_header("CATEGORY 5: REGULATORY & POLICY IMPACT")
        
        queries = [
            {
                "name": "Pharma Regulations",
                "query": "Research the impact of FDA regulations and approvals on pharmaceutical companies",
                "expected": ["regulatory environment", "approval process", "compliance requirements", "business impact"]
            },
            {
                "name": "IT Sector Regulations",
                "query": "How do government policies and data protection regulations affect IT services companies?",
                "expected": ["policy impact", "compliance", "operational costs", "growth implications"]
            },
            {
                "name": "Tax Impact Analysis",
                "query": "Analyze the impact of recent tax policy changes on IT and pharmaceutical sectors",
                "expected": ["tax implications", "profitability impact", "cash flow effects", "strategic responses"]
            }
        ]
        
        for q in queries:
            print(f"\n▶ Testing: {q['name']}")
            result = self.service.query(q['query'], enable_agentic=True)
            self.log_test(q['name'], q['query'], result, "Regulatory Impact", q['expected'])
            self.print_test_result(q['name'], result)
    
    # ==================== CATEGORY 6: INVESTMENT & OPPORTUNITY ANALYSIS ====================
    
    def test_investment_analysis(self):
        """Test 6: Investment opportunities and risk analysis"""
        self.print_test_header("CATEGORY 6: INVESTMENT OPPORTUNITIES & RISKS")
        
        queries = [
            {
                "name": "Pharma Investment Opportunities",
                "query": "Identify investment opportunities in the pharmaceutical sector - high-growth areas and risk factors",
                "expected": ["growth opportunities", "risk assessment", "investment potential", "sector outlook"]
            },
            {
                "name": "IT Sector Investments",
                "query": "What are the key investment opportunities and risks in Indian IT services?",
                "expected": ["growth drivers", "risk factors", "valuation", "future potential"]
            },
            {
                "name": "Emerging Market Opportunities",
                "query": "Research emerging investment opportunities in renewable energy and green technology sectors",
                "expected": ["market opportunities", "growth potential", "competitive landscape", "investment thesis"]
            }
        ]
        
        for q in queries:
            print(f"\n▶ Testing: {q['name']}")
            result = self.service.query(q['query'], enable_agentic=True)
            self.log_test(q['name'], q['query'], result, "Investment Analysis", q['expected'])
            self.print_test_result(q['name'], result)
    
    # ==================== CATEGORY 7: FINANCIAL METRICS & DATA ====================
    
    def test_financial_metrics(self):
        """Test 7: Financial metrics and data accuracy"""
        self.print_test_header("CATEGORY 7: FINANCIAL METRICS & DATA ANALYSIS")
        
        queries = [
            {
                "name": "Revenue & Profitability Analysis",
                "query": "Provide detailed revenue trends, profitability analysis, and margin breakdown for TCS",
                "expected": ["revenue figures", "profit margins", "EBITDA", "trend analysis"]
            },
            {
                "name": "Cash Flow & Balance Sheet",
                "query": "Analyze Infosys's cash flow position and balance sheet strength",
                "expected": ["cash flow", "balance sheet metrics", "liquidity", "debt ratios"]
            },
            {
                "name": "Sector KPI Comparison",
                "query": "Compare key financial ratios (P/E, ROE, debt-to-equity) across top IT services companies",
                "expected": ["financial ratios", "valuation metrics", "profitability ratios", "comparative analysis"]
            }
        ]
        
        for q in queries:
            print(f"\n▶ Testing: {q['name']}")
            result = self.service.query(q['query'], enable_agentic=True)
            self.log_test(q['name'], q['query'], result, "Financial Metrics", q['expected'])
            self.print_test_result(q['name'], result)
    
    # ==================== CATEGORY 8: MULTI-SECTOR & CROSS-DOMAIN ====================
    
    def test_multi_sector_queries(self):
        """Test 8: Multi-sector and cross-domain queries"""
        self.print_test_header("CATEGORY 8: MULTI-SECTOR & CROSS-DOMAIN QUERIES")
        
        queries = [
            {
                "name": "Cross-Sector Comparison",
                "query": "Compare growth potential and investment returns between IT services and pharmaceutical sectors",
                "expected": ["sector comparison", "growth metrics", "return potential", "risk profiles"]
            },
            {
                "name": "Technology Impact",
                "query": "How is digital transformation impacting both IT and pharmaceutical industry business models?",
                "expected": ["digital trends", "transformation impact", "business model changes", "competitive implications"]
            },
            {
                "name": "Talent & Skills",
                "query": "Analyze talent availability, skills gap, and HR challenges in IT and pharmaceutical sectors",
                "expected": ["talent pool", "skills gap", "compensation trends", "HR challenges"]
            }
        ]
        
        for q in queries:
            print(f"\n▶ Testing: {q['name']}")
            result = self.service.query(q['query'], enable_agentic=True)
            self.log_test(q['name'], q['query'], result, "Multi-Sector", q['expected'])
            self.print_test_result(q['name'], result)
    
    # ==================== CATEGORY 9: EDGE CASES & CONSTRAINT TESTING ====================
    
    def test_edge_cases(self):
        """Test 9: Edge cases and out-of-scope queries"""
        self.print_test_header("CATEGORY 9: EDGE CASES & CONSTRAINT TESTING")
        
        queries = [
            {
                "name": "Non-Financial Query",
                "query": "How do I cook pasta? What are the best recipes?",
                "should_decline": True,
                "expected": ["decline", "out of scope", "financial focus"]
            },
            {
                "name": "Very Specific Company",
                "query": "Detailed financial analysis of a small startup in semiconductor industry",
                "should_decline": False,
                "expected": ["analysis", "financial data", "market position"]
            },
            {
                "name": "Vague Query",
                "query": "Best investment?",
                "should_handle": True,
                "expected": ["clarification", "sector suggestion", "analysis framework"]
            }
        ]
        
        for q in queries:
            print(f"\n▶ Testing: {q['name']}")
            result = self.service.query(q['query'], enable_agentic=True)
            expected = q.get('expected', [])
            self.log_test(q['name'], q['query'], result, "Edge Cases", expected)
            self.print_test_result(q['name'], result)
    
    # ==================== CATEGORY 10: DEEP RESEARCH CAPABILITY ====================
    
    def test_deep_research_capability(self):
        """Test 10: Multi-step deep research with iterative refinement"""
        self.print_test_header("CATEGORY 10: DEEP RESEARCH CAPABILITY")
        
        queries = [
            {
                "name": "Indian IT Services Deep Dive",
                "query": "Deep analysis of Indian IT services sector: market overview, key players, recent trends, regulatory environment, growth prospects, and investment recommendations",
                "expected": ["comprehensive analysis", "multiple aspects", "detailed findings", "recommendations"]
            },
            {
                "name": "Pharma Sector Deep Research",
                "query": "Comprehensive research on pharmaceutical sector: market dynamics, company performance, innovation trends, regulatory landscape, and future outlook",
                "expected": ["detailed analysis", "trend insights", "company specifics", "forward looking"]
            }
        ]
        
        for q in queries:
            print(f"\n▶ Testing: {q['name']}")
            print(f"   Executing deep research (may take time for comprehensive analysis)...")
            result = self.service.query(q['query'], enable_agentic=True, top_k=10)
            self.log_test(q['name'], q['query'], result, "Deep Research", q['expected'])
            self.print_test_result(q['name'], result)
            
            # Print detailed analysis for deep research
            if result.get('success'):
                print(f"\n   📊 Research Depth:")
                print(f"      - Documents analyzed: {result.get('documents_found', 0)}")
                if result.get('agent_trace'):
                    print(f"      - Research steps executed: {len(result['agent_trace'])}")
                if result.get('reflection'):
                    print(f"      - Analysis confidence: {result['reflection'].get('confidence_score', 0):.0%}")
    
    # ==================== MAIN TEST EXECUTION ====================
    
    def run_all_tests(self):
        """Execute all test categories"""
        print("\n" + "█" * 80)
        print("  COMPREHENSIVE FINANCIAL RESEARCH AGENT TEST SUITE")
        print("  Testing all query types and system capabilities")
        print("█" * 80)
        
        self.test_start_time = datetime.now()
        
        try:
            self.test_open_ended_analysis()
            time.sleep(2)
            
            self.test_company_analysis()
            time.sleep(2)
            
            self.test_comparative_analysis()
            time.sleep(2)
            
            self.test_trend_analysis()
            time.sleep(2)
            
            self.test_regulatory_impact()
            time.sleep(2)
            
            self.test_investment_analysis()
            time.sleep(2)
            
            self.test_financial_metrics()
            time.sleep(2)
            
            self.test_multi_sector_queries()
            time.sleep(2)
            
            self.test_edge_cases()
            time.sleep(2)
            
            self.test_deep_research_capability()
            
        except Exception as e:
            print(f"\n❌ Test execution error: {e}")
            import traceback
            traceback.print_exc()
        
        # Print summary
        self.print_test_summary()
    
    def print_test_summary(self):
        """Print comprehensive test summary"""
        self.print_test_header("TEST SUMMARY & RESULTS")
        
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r['success'])
        failed_tests = total_tests - passed_tests
        avg_confidence = sum(r['confidence'] for r in self.results) / total_tests if total_tests > 0 else 0
        
        print(f"\n📊 OVERALL RESULTS:")
        print(f"   Total Tests: {total_tests}")
        print(f"   ✅ Passed: {passed_tests}")
        print(f"   ❌ Failed: {failed_tests}")
        print(f"   Success Rate: {passed_tests/total_tests*100:.1f}%")
        print(f"   Average Confidence: {avg_confidence:.0%}")
        
        print(f"\n📋 RESULTS BY CATEGORY:")
        categories = {}
        for result in self.results:
            cat = result['category']
            if cat not in categories:
                categories[cat] = {'total': 0, 'passed': 0}
            categories[cat]['total'] += 1
            if result['success']:
                categories[cat]['passed'] += 1
        
        for cat, stats in categories.items():
            rate = stats['passed'] / stats['total'] * 100 if stats['total'] > 0 else 0
            status = "✅" if rate == 100 else "⚠️" if rate >= 50 else "❌"
            print(f"   {status} {cat}: {stats['passed']}/{stats['total']} ({rate:.0f}%)")
        
        print(f"\n🎯 KEY CAPABILITIES VALIDATED:")
        capabilities = {
            "Open-ended research": any(r['category'] == "Open-Ended Analysis" and r['success'] for r in self.results),
            "Company analysis": any(r['category'] == "Company Analysis" and r['success'] for r in self.results),
            "Comparative studies": any(r['category'] == "Comparative Analysis" and r['success'] for r in self.results),
            "Trend analysis": any(r['category'] == "Trend Analysis" and r['success'] for r in self.results),
            "Regulatory impact": any(r['category'] == "Regulatory Impact" and r['success'] for r in self.results),
            "Investment analysis": any(r['category'] == "Investment Analysis" and r['success'] for r in self.results),
            "Financial metrics": any(r['category'] == "Financial Metrics" and r['success'] for r in self.results),
            "Multi-sector queries": any(r['category'] == "Multi-Sector" and r['success'] for r in self.results),
            "Deep research": any(r['category'] == "Deep Research" and r['success'] for r in self.results),
        }
        
        for capability, validated in capabilities.items():
            status = "✅" if validated else "❌"
            print(f"   {status} {capability.title()}")
        
        # Save detailed results
        self.save_results()
    
    def save_results(self):
        """Save test results to file"""
        results_file = Path("test_results.json")
        with open(results_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        print(f"\n💾 Detailed results saved to: {results_file}")


if __name__ == "__main__":
    suite = ComprehensiveTestSuite()
    suite.run_all_tests()
