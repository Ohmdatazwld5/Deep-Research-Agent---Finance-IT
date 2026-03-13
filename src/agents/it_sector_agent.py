"""
IT Sector Research Agent
Specialized agent for Information Technology sector.
"""

from typing import Dict, Any
import time

from src.agents.base_agent import BaseResearchAgent
from src.agents.state import ResearchState, ResearchStep
from src.utils.logger import get_logger
from src.services.sector_intelligence import DealWinsTracker, DigitalRevenueTracker  # 🔥 NEW


class ITSectorAgent(BaseResearchAgent):
    """Specialized research agent for IT Services sector"""
    
    def __init__(self):
        super().__init__(sector="IT")
        self.logger = get_logger()
        
        # 🔥 FEATURE #3: Sector-specific intelligence trackers
        self.deal_tracker = DealWinsTracker()
        self.digital_tracker = DigitalRevenueTracker()
        
        # ✅ NEW: IT Sector-specific system prompt
        self.sector_system_prompt = """You are an IT Services & Technology Sector Research Expert.

SECTOR FOCUS: IT Services, Cloud Computing, Software, Digital Transformation

Core Expertise:
- IT services industry dynamics (consulting, outsourcing, BPO)
- Digital transformation trends (cloud, AI/ML, automation)
- Client acquisition and retention metrics
- Offshore vs. onshore delivery models
- Employee utilization and attrition rates
- Deal wins and pipeline strength
- Technology stack evolution

Key Metrics to Track:
- Revenue per employee (industry avg: $50K-$80K)
- Utilization rate (target: 75-85%)
- Attrition rate (industry benchmark: 15-20%)
- Operating margin (healthy: 18-25%)
- Digital revenue % (future growth indicator)
- Large deal wins (>$100M TCV)
- Client concentration (top 5/10 clients %)
- Cloud/AI revenue growth rate

Market Dynamics:
- Shift from traditional IT to digital services
- Cloud migration and managed services demand
- AI/automation impact on pricing and margins
- Talent war and wage inflation
- Vertical diversification (BFSI, Retail, Manufacturing)
- Geographic expansion (US, EU, APAC)
- Strategic partnerships (AWS, Azure, Google Cloud)

Companies to Monitor:
- Indian IT Giants: TCS, Infosys, Wipro, HCL Tech, Tech Mahindra, LTI Mindtree
- Global Leaders: Accenture, Cognizant, Capgemini, IBM, DXC
- Cloud/SaaS: Microsoft, Salesforce, ServiceNow, Workday
- Pure-play AI: OpenAI, Anthropic, Databricks

Research Approach:
1. Analyze revenue growth trends (QoQ, YoY)
2. Assess margin sustainability amid wage inflation
3. Track digital revenue as % of total (transformation indicator)
4. Monitor large deal wins and pipeline strength
5. Evaluate client diversification and dependency
6. Assess talent metrics (attrition, hiring, utilization)
7. Identify technology differentiation (AI, cloud, automation)

Always prioritize:
- Operating margin stability
- Digital/cloud revenue acceleration
- Large deal momentum
- Talent retention strategies
- Client concentration risks
- Technology investments (R&D, acquisitions)
"""
        
        # IT-specific knowledge
        self.major_companies = [
            "Infosys", "TCS", "Wipro", "HCL Technologies", "Tech Mahindra",
            "LTI Mindtree", "Persistent Systems", "Mphasis", "Coforge"
        ]
        
        self.key_metrics = [
            "revenue_per_employee",
            "utilization_rate",
            "attrition_rate",
            "digital_revenue_percentage",
            "cloud_revenue_growth",
            "operating_margin",
            "deal_wins"
        ]
        
        self.trends_to_explore = [
            "digital transformation",
            "cloud migration",
            "AI and ML adoption",
            "cybersecurity",
            "automation",
            "product engineering services"
        ]
    
    def analyze_results(self, state: ResearchState) -> ResearchState:
        """
        IT sector-specific analysis of research results.
        """
        self.logger.info("Performing IT sector-specific analysis")
        
        try:
            # Extract company mentions from research
            companies_mentioned = self._extract_companies(state)
            
            # Fetch financial data for mentioned companies
            financial_data = {}
            for company in companies_mentioned[:5]:  # Limit to top 5
                ticker = self._get_company_ticker(company)
                if ticker:
                    start_time = time.time()
                    data = self.data_fetcher.get_financials(ticker)
                    duration = time.time() - start_time
                    
                    if data and 'error' not in data:
                        financial_data[company] = data
                        
                        # Log step
                        step = ResearchStep(
                            step_number=state['current_step'] + 1,
                            step_type="data_fetch",
                            description=f"Fetched financial data for {company}",
                            query=ticker,
                            results={'company': company},
                            duration=duration,
                            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
                        )
                        state['research_steps'].append(step)
                        state['current_step'] += 1
                        
                        self.logger.log_research_step(
                            state['current_step'],
                            "data_fetch",
                            f"Financial data for {company}",
                            ticker,
                            1,
                            duration
                        )
            
            state['financial_data'] = financial_data
            
            # Perform IT sector analysis
            if financial_data:
                sector_analysis = self._perform_sector_analysis(financial_data, state)
                state['financial_analysis'] = sector_analysis
                
                # Extract IT-specific KPIs
                sector_kpis = self._extract_it_kpis(financial_data, state)
                state['sector_kpis'] = sector_kpis
            
            # 🔥 FEATURE #3: Extract IT sector intelligence (deal wins, digital revenue)
            web_results = state.get('web_search_results', [])
            if web_results:
                self.logger.info("💼 Extracting IT sector intelligence...")
                deal_wins = self.deal_tracker.extract_deal_wins(web_results)
                state['deal_wins'] = deal_wins
                
                digital_metrics = self.digital_tracker.extract_digital_metrics(web_results)
                state['digital_metrics'] = digital_metrics
                
                self.logger.success("✅ Sector intelligence extraction complete")
            
            # Generate key findings (only if not already generated to prevent duplication)
            if not state.get('key_findings'):  # ✅ FIX: Only generate once
                key_findings = self._generate_key_findings(state)
                state['key_findings'] = key_findings  # ✅ FIX: Use assignment, not extend (operator.add causes duplication)
            
            state['status'] = "reporting"
            self.logger.success("IT sector analysis completed")
            
        except Exception as e:
            self.logger.error(f"Error in IT sector analysis: {str(e)}")
            state['error'] = str(e)
            state['status'] = "failed"
        
        return state
    
    def _extract_companies(self, state: ResearchState) -> list:
        """Extract IT company names mentioned in research"""
        companies = []
        
        # Check in search results
        for result in state['web_search_results']:
            content = result.get('content', '') + ' ' + result.get('title', '')
            for company in self.major_companies:
                if company.lower() in content.lower() and company not in companies:
                    companies.append(company)
        
        # Check in original query
        for company in self.major_companies:
            if company.lower() in state['original_query'].lower() and company not in companies:
                companies.append(company)
        
        self.logger.debug(f"Extracted companies: {companies}")
        return companies
    
    def _get_company_ticker(self, company_name: str) -> str:
        """Get stock ticker for IT company"""
        # Indian IT companies tickers (NSE)
        ticker_map = {
            "Infosys": "INFY.NS",
            "TCS": "TCS.NS",
            "Wipro": "WIPRO.NS",
            "HCL Technologies": "HCLTECH.NS",
            "Tech Mahindra": "TECHM.NS",
            "LTI Mindtree": "LTIM.NS",
            "Persistent Systems": "PERSISTENT.NS",
            "Mphasis": "MPHASIS.NS",
            "Coforge": "COFORGE.NS"
        }
        
        return ticker_map.get(company_name, "")
    
    def _perform_sector_analysis(
        self,
        financial_data: Dict[str, Any],
        state: ResearchState
    ) -> Dict[str, Any]:
        """Perform comprehensive IT sector financial analysis"""
        analysis = {
            'companies_analyzed': list(financial_data.keys()),
            'sector_averages': {},
            'comparative_metrics': {}
        }
        
        # Calculate sector averages using analysis engine
        for company, data in financial_data.items():
            try:
                company_analysis = self.analysis_engine.analyze_company(
                    financial_data=data,
                    market_data=None,
                    sector="IT"
                )
                
                analysis['comparative_metrics'][company] = company_analysis.get('ratios', {})
                
            except Exception as e:
                self.logger.error(f"Error analyzing {company}: {str(e)}")
        
        return analysis
    
    def _extract_it_kpis(
        self,
        financial_data: Dict[str, Any],
        state: ResearchState
    ) -> Dict[str, Any]:
        """Extract IT sector-specific KPIs"""
        kpis = {}
        
        for company, data in financial_data.items():
            try:
                company_kpis = self.analysis_engine.sector_analyzer.calculate_it_sector_kpis(data)
                kpis[company] = company_kpis
                
            except Exception as e:
                self.logger.error(f"Error calculating KPIs for {company}: {str(e)}")
        
        return kpis
    
    def _generate_key_findings(self, state: ResearchState) -> list:
        """Generate key findings from IT sector research"""
        findings = []
        
        # Finding 1: Companies analyzed
        if state['financial_data']:
            companies = list(state['financial_data'].keys())
            findings.append(
                f"Analyzed {len(companies)} IT companies: {', '.join(companies)}"
            )
        
        # Finding 2: Research depth
        findings.append(
            f"Conducted {len(state['research_steps'])} research steps "
            f"across {state['iteration_count']} iterations"
        )
        
        # Finding 3: Data sources
        findings.append(
            f"Gathered insights from {len(state['web_search_results'])} sources"
        )
        
        # Finding 4: Topics explored
        if state['topics_explored']:
            findings.append(
                f"Explored topics: {', '.join(state['topics_explored'][:5])}"
            )
        
        # Finding 5: Sector-specific insight
        findings.append(
            "IT sector analysis includes metrics on digital transformation, "
            "cloud revenue, utilization rates, and operational efficiency"
        )
        
        return findings
    
    def _get_analysis_context(self, state: ResearchState) -> str:
        """Build context-specific prompt for IT analysis"""
        context = f"{self.sector_system_prompt}\n\n"
        context += f"Current Research Query: {state['original_query']}\n\n"
        
        if state.get('financial_data'):
            companies = list(state['financial_data'].keys())
            context += f"Companies under analysis: {', '.join(companies)}\n\n"
        
        context += """Focus your analysis on:
1. Revenue growth trajectory (digital vs. traditional)
2. Operating margin trends and sustainability
3. Large deal wins and pipeline visibility
4. Talent metrics (attrition, utilization, hiring)
5. Client concentration and diversification
6. Technology investments (cloud, AI, automation)
7. Competitive positioning in digital services

Provide data-driven insights with specific metrics and YoY comparisons."""
        
        return context


def create_it_agent() -> ITSectorAgent:
    """Factory function to create IT sector agent"""
    return ITSectorAgent()
