"""
Data Fetcher Service - Handles all external data acquisition.
Integrates web search, financial APIs, and document processing.
"""

from typing import List, Dict, Any, Optional
import time
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor, as_completed
import yfinance as yf
import requests
from bs4 import BeautifulSoup
from tenacity import retry, stop_after_attempt, wait_exponential

from src.config.settings import get_settings
from src.utils.logger import get_logger


class WebSearchService:
    """Web search integration with multiple providers"""
    
    def __init__(self):
        self.settings = get_settings()
        self.config = self.settings.search
        self.logger = get_logger()
        self.provider = self.config.get_available_provider()
        self.logger.info(f"WebSearch initialized with provider: {self.provider}")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def search_tavily(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search using Tavily AI (best for research)"""
        try:
            from tavily import TavilyClient
            
            client = TavilyClient(api_key=self.config.tavily_api_key)
            
            response = client.search(
                query=query,
                search_depth=self.config.tavily_search_depth,
                max_results=max_results,
                include_answer=True,
                include_raw_content=False
            )
            
            results = []
            for result in response.get('results', []):
                results.append({
                    'title': result.get('title', ''),
                    'url': result.get('url', ''),
                    'content': result.get('content', ''),
                    'score': result.get('score', 0),
                    'published_date': result.get('published_date'),
                    'source': 'tavily'
                })
            
            self.logger.debug(f"Tavily search for '{query}' returned {len(results)} results")
            return results
            
        except Exception as e:
            self.logger.error(f"Tavily search error: {str(e)}")
            return []
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def search_serpapi(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search using SerpAPI"""
        try:
            from serpapi import GoogleSearch
            
            params = {
                "q": query,
                "api_key": self.config.serpapi_key,
                "num": max_results
            }
            
            search = GoogleSearch(params)
            response = search.get_dict()
            
            results = []
            for result in response.get('organic_results', [])[:max_results]:
                results.append({
                    'title': result.get('title', ''),
                    'url': result.get('link', ''),
                    'content': result.get('snippet', ''),
                    'source': 'serpapi'
                })
            
            self.logger.debug(f"SerpAPI search for '{query}' returned {len(results)} results")
            return results
            
        except Exception as e:
            self.logger.error(f"SerpAPI search error: {str(e)}")
            return []
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def search_duckduckgo(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """Search using DuckDuckGo (free fallback)"""
        try:
            from duckduckgo_search import DDGS
            
            with DDGS() as ddgs:
                search_results = list(ddgs.text(query, max_results=max_results))
            
            results = []
            for result in search_results:
                results.append({
                    'title': result.get('title', ''),
                    'url': result.get('href', ''),
                    'content': result.get('body', ''),
                    'source': 'duckduckgo'
                })
            
            self.logger.debug(f"DuckDuckGo search for '{query}' returned {len(results)} results")
            return results
            
        except Exception as e:
            self.logger.error(f"DuckDuckGo search error: {str(e)}")
            return []
    
    def search(self, query: str, max_results: int = 5, state: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Perform web search using configured provider.
        Now with source tracking for inline citations.
        
        Args:
            query: Search query
            max_results: Maximum number of results
            state: Research state (for source ID tracking)
        
        Returns:
            List of search results with source IDs
        """
        start_time = time.time()
        
        if self.provider == "tavily":
            results = self.search_tavily(query, max_results)
        elif self.provider == "serpapi":
            results = self.search_serpapi(query, max_results)
        elif self.provider == "duckduckgo":
            results = self.search_duckduckgo(query, max_results)
        else:
            self.logger.warning("No search provider available, returning empty results")
            results = []
        
        # 🔥 FEATURE #1: Assign unique source IDs for inline citations
        if state is not None and results:
            for result in results:
                state['source_counter'] += 1
                source_id = state['source_counter']
                result['source_id'] = source_id
                
                # Add to sources list for reference section
                state['sources'].append({
                    'id': source_id,
                    'title': result.get('title', 'Untitled'),
                    'url': result.get('url', ''),
                    'type': 'web_search',
                    'provider': result.get('source', self.provider),
                    'retrieved_at': datetime.now().isoformat()
                })
                
                self.logger.debug(f"📌 Assigned source ID [{source_id}] to: {result.get('title', '')[:50]}")
        
        duration = time.time() - start_time
        self.logger.log_performance_metric(f"web_search_{self.provider}", duration)
        
        return results


class FinancialDataService:
    """Financial data integration with multiple APIs"""
    
    def __init__(self):
        self.settings = get_settings()
        self.config = self.settings.financial_api
        self.logger = get_logger()
    
    def get_stock_data(
        self,
        symbol: str,
        period: str = "1y",
        interval: str = "1d"
    ) -> Dict[str, Any]:
        """
        Get stock data using yfinance.
        
        Args:
            symbol: Stock ticker symbol
            period: Time period (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)
            interval: Data interval (1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h, 1d, 5d, 1wk, 1mo, 3mo)
        
        Returns:
            Dictionary with stock data
        """
        try:
            ticker = yf.Ticker(symbol)
            
            # Get historical data
            hist = ticker.history(period=period, interval=interval)
            
            # Get company info
            info = ticker.info
            
            # Get financial statements
            financials = ticker.financials
            balance_sheet = ticker.balance_sheet
            cashflow = ticker.cashflow
            
            return {
                'symbol': symbol,
                'company_name': info.get('longName', ''),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'market_cap': info.get('marketCap', 0),
                'current_price': info.get('currentPrice', 0),
                'pe_ratio': info.get('trailingPE', 0),
                'dividend_yield': info.get('dividendYield', 0),
                'historical_data': hist.to_dict() if not hist.empty else {},
                'info': info,
                'financials': financials.to_dict() if financials is not None and not financials.empty else {},
                'balance_sheet': balance_sheet.to_dict() if balance_sheet is not None and not balance_sheet.empty else {},
                'cashflow': cashflow.to_dict() if cashflow is not None and not cashflow.empty else {},
                'fetched_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error fetching stock data for {symbol}: {str(e)}")
            return {'error': str(e), 'symbol': symbol}
    
    def get_company_financials(self, symbol: str) -> Dict[str, Any]:
        """
        Get detailed company financials.
        
        Args:
            symbol: Stock ticker symbol
        
        Returns:
            Dictionary with financial metrics
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # Extract key financial metrics
            metrics = {
                'symbol': symbol,
                'company_name': info.get('longName', ''),
                
                # Profitability
                'gross_margin': info.get('grossMargins', 0),
                'operating_margin': info.get('operatingMargins', 0),
                'profit_margin': info.get('profitMargins', 0),
                'roe': info.get('returnOnEquity', 0),
                'roa': info.get('returnOnAssets', 0),
                
                # Valuation
                'pe_ratio': info.get('trailingPE', 0),
                'forward_pe': info.get('forwardPE', 0),
                'peg_ratio': info.get('pegRatio', 0),
                'price_to_book': info.get('priceToBook', 0),
                'price_to_sales': info.get('priceToSalesTrailing12Months', 0),
                'ev_to_ebitda': info.get('enterpriseToEbitda', 0),
                
                # Growth
                'revenue_growth': info.get('revenueGrowth', 0),
                'earnings_growth': info.get('earningsGrowth', 0),
                
                # Financial Health
                'current_ratio': info.get('currentRatio', 0),
                'quick_ratio': info.get('quickRatio', 0),
                'debt_to_equity': info.get('debtToEquity', 0),
                'total_cash': info.get('totalCash', 0),
                'total_debt': info.get('totalDebt', 0),
                
                # Size
                'market_cap': info.get('marketCap', 0),
                'enterprise_value': info.get('enterpriseValue', 0),
                
                # Other
                'beta': info.get('beta', 0),
                'fifty_two_week_high': info.get('fiftyTwoWeekHigh', 0),
                'fifty_two_week_low': info.get('fiftyTwoWeekLow', 0),
                
                'fetched_at': datetime.now().isoformat()
            }
            
            return metrics
            
        except Exception as e:
            self.logger.error(f"Error fetching financials for {symbol}: {str(e)}")
            return {'error': str(e), 'symbol': symbol}
    
    def search_company_ticker(self, company_name: str) -> Optional[str]:
        """
        Search for company ticker symbol.
        
        Args:
            company_name: Company name
        
        Returns:
            Ticker symbol or None
        """
        try:
            # Try common Indian stock exchanges
            suffixes = ['.NS', '.BO', '']  # NSE, BSE, US
            
            for suffix in suffixes:
                try:
                    test_symbol = company_name.upper().replace(' ', '') + suffix
                    ticker = yf.Ticker(test_symbol)
                    info = ticker.info
                    
                    if info and 'symbol' in info:
                        self.logger.debug(f"Found ticker {test_symbol} for {company_name}")
                        return test_symbol
                except:
                    continue
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error searching ticker for {company_name}: {str(e)}")
            return None


class DocumentProcessor:
    """Process and extract content from documents"""
    
    def __init__(self):
        self.logger = get_logger()
    
    def fetch_webpage_content(self, url: str) -> Dict[str, Any]:
        """
        Fetch and extract content from a webpage.
        
        Args:
            url: Webpage URL
        
        Returns:
            Dictionary with extracted content
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text
            text = soup.get_text()
            
            # Clean up
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            # Get title
            title = soup.title.string if soup.title else url
            
            return {
                'url': url,
                'title': title,
                'content': text[:5000],  # Limit content length
                'fetched_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error fetching webpage {url}: {str(e)}")
            return {'url': url, 'error': str(e)}


class DataFetcher:
    """Main data fetcher orchestrating all data sources"""
    
    def __init__(self):
        self.web_search = WebSearchService()
        self.financial_data = FinancialDataService()
        self.document_processor = DocumentProcessor()
        self.logger = get_logger()
    
    def search_web(self, query: str, max_results: int = 5, state: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Web search wrapper with state support for source tracking"""
        return self.web_search.search(query, max_results, state)
    
    def search_web_parallel(self, queries: List[str], max_results: int = 5) -> List[Dict[str, Any]]:
        """
        ⚡ NEW: Execute multiple web searches in parallel for faster results
        
        Args:
            queries: List of search queries to execute
            max_results: Maximum results per query
        
        Returns:
            Combined list of all search results
        """
        all_results = []
        
        with ThreadPoolExecutor(max_workers=min(len(queries), 3)) as executor:
            # Submit all searches
            future_to_query = {
                executor.submit(self.web_search.search, query, max_results): query 
                for query in queries
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_query):
                query = future_to_query[future]
                try:
                    results = future.result(timeout=30)
                    all_results.extend(results)
                    self.logger.debug(f"Parallel search '{query}' returned {len(results)} results")
                except Exception as e:
                    self.logger.error(f"Parallel search failed for '{query}': {str(e)}")
        
        self.logger.info(f"⚡ Parallel search: {len(queries)} queries → {len(all_results)} results")
        return all_results
    
    def get_stock_info(self, symbol: str) -> Dict[str, Any]:
        """Get stock information wrapper"""
        return self.financial_data.get_stock_data(symbol)
    
    def get_financials(self, symbol: str) -> Dict[str, Any]:
        """Get financial metrics wrapper"""
        return self.financial_data.get_company_financials(symbol)
    
    def get_financials_batch(self, symbols: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        ⚡ NEW: Fetch financials for multiple symbols in parallel
        
        Args:
            symbols: List of stock symbols
        
        Returns:
            Dictionary mapping symbol to financial data
        """
        results = {}
        
        with ThreadPoolExecutor(max_workers=min(len(symbols), 5)) as executor:
            future_to_symbol = {
                executor.submit(self.financial_data.get_company_financials, symbol): symbol 
                for symbol in symbols
            }
            
            for future in as_completed(future_to_symbol):
                symbol = future_to_symbol[future]
                try:
                    data = future.result(timeout=20)
                    results[symbol] = data
                except Exception as e:
                    self.logger.error(f"Failed to fetch financials for {symbol}: {str(e)}")
                    results[symbol] = {'error': str(e)}
        
        self.logger.info(f"⚡ Batch financials: {len(symbols)} symbols fetched")
        return results
    
    def fetch_url(self, url: str) -> Dict[str, Any]:
        """Fetch webpage content wrapper"""
        return self.document_processor.fetch_webpage_content(url)


# Singleton instance
_data_fetcher: Optional[DataFetcher] = None


def get_data_fetcher() -> DataFetcher:
    """Get or create global DataFetcher instance"""
    global _data_fetcher
    if _data_fetcher is None:
        _data_fetcher = DataFetcher()
    return _data_fetcher