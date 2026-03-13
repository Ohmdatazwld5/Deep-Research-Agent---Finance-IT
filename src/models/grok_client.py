"""
Grok AI Client for xAI API integration.
Provides LLM capabilities using Grok models via OpenAI-compatible API.
"""

from typing import List, Dict, Any, Optional, Generator
import time
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from src.config.settings import get_settings
from src.utils.logger import get_logger


class GrokClient:
    """
    Client for interacting with xAI's Grok models.
    Uses OpenAI-compatible API interface.
    """
    
    def __init__(self, use_reasoning: Optional[bool] = None):
        self.settings = get_settings()
        self.config = self.settings.xai
        self.logger = get_logger()
        
        # 🔥 NEW: Set reasoning mode if specified
        if use_reasoning is not None:
            self.config.set_reasoning_mode(use_reasoning)
        
        # Initialize OpenAI client with xAI endpoint
        self.client = OpenAI(
            api_key=self.config.api_key,
            base_url=self.config.base_url,
            timeout=self.config.timeout,
            max_retries=self.config.max_retries
        )
        
        active_model = self.config.get_active_model()
        reasoning_status = "WITH reasoning" if self.config.use_reasoning else "WITHOUT reasoning"
        self.logger.info(f"Initialized Grok client with model: {active_model} ({reasoning_status})")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type(Exception)
    )
    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        stream: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate chat completion using Grok model.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens to generate
            stream: Whether to stream the response
            **kwargs: Additional parameters for the API
        
        Returns:
            Response dictionary or generator if streaming
        """
        try:
            start_time = time.time()
            
            # Use dynamically selected model (reasoning or non-reasoning)
            active_model = self.config.get_active_model()
            
            response = self.client.chat.completions.create(
                model=active_model,
                messages=messages,
                temperature=temperature or self.config.temperature,
                max_tokens=max_tokens or self.config.max_tokens,
                stream=stream,
                **kwargs
            )
            
            duration = time.time() - start_time
            
            if stream:
                return response
            
            # Log performance
            self.logger.log_performance_metric("grok_api_latency", duration)
            self.logger.debug(
                f"Grok API call completed in {duration:.2f}s | "
                f"Tokens: {response.usage.total_tokens if hasattr(response, 'usage') else 'N/A'}"
            )
            
            return response
            
        except Exception as e:
            self.logger.error(f"Grok API error: {str(e)}")
            raise
    
    def _fix_formatting(self, text: str) -> str:
        """
        Post-process LLM output to fix currency and number formatting issues.
        
        Fixes patterns like:
        - "$9.5billionin2022" → "$9.5 billion in 2022"
        - "Rs.3,028crore" → "Rs. 3,028 crore"
        - "$200−$350" → "$200-$350" (math minus to hyphen)
        """
        import re
        
        # Fix: $X.Xbillion → $X.X billion
        text = re.sub(r'(\$[\d,\.]+)(billion|million|trillion)', r'\1 \2', text)
        
        # Fix: Rs.X,Xcrore → Rs. X,X crore
        text = re.sub(r'(Rs\.?)([\d,]+)(crore|lakh)', r'\1 \2 \3', text)
        
        # Fix: billionin → billion in
        text = re.sub(r'(billion|million|trillion|crore|lakh)(in|from|by|to|at)', r'\1 \2', text)
        
        # Fix: 2022and → 2022 and
        text = re.sub(r'(\d{4})(and|from|to|with|for)', r'\1 \2', text)
        
        # Fix: math minus (−) to regular hyphen (-)
        text = text.replace('−', '-')
        
        # Fix: Remove spaces between $ and numbers that shouldn't be there
        text = re.sub(r'\$\s+(\d)', r'$\1', text)
        
        return text
    
    def generate_text(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Generate text from a simple prompt.
        
        Args:
            prompt: User prompt
            system_message: Optional system message
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
        
        Returns:
            Generated text string
        """
        messages = []
        
        if system_message:
            messages.append({"role": "system", "content": system_message})
        
        messages.append({"role": "user", "content": prompt})
        
        response = self.chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        
        # ✅ Handle None response from API
        content = response.choices[0].message.content
        if content is None:
            return ""
        
        # 🔥 POST-PROCESS: Fix currency and number formatting issues
        content = self._fix_formatting(content)
        
        return content
    
    def generate_streaming(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Generator[str, None, None]:
        """
        Generate text with streaming for real-time output.
        
        Args:
            prompt: User prompt
            system_message: Optional system message
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
        
        Yields:
            Text chunks as they are generated
        """
        messages = []
        
        if system_message:
            messages.append({"role": "system", "content": system_message})
        
        messages.append({"role": "user", "content": prompt})
        
        stream = self.chat_completion(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    def analyze_query(self, query: str) -> Dict[str, Any]:
        """
        Analyze a financial research query to understand intent and scope.
        
        Args:
            query: User's research query
        
        Returns:
            Analysis dictionary with query classification
        """
        system_message = """You are a financial research query analyzer. Analyze the given query and provide:
1. Query type (company_analysis, sector_analysis, comparative_study, trend_analysis, etc.)
2. Sector(s) involved (IT, Pharma, Banking, etc.)
3. Key entities mentioned (company names, products, etc.)
4. Research depth required (quick, standard, deep, comprehensive)
5. Specific aspects to investigate

Return your analysis in a structured JSON format."""

        prompt = f"Analyze this financial research query: {query}"
        
        response = self.generate_text(
            prompt=prompt,
            system_message=system_message,
            temperature=0.3  # Lower temperature for more focused analysis
        )
        
        # Parse response (in production, add proper JSON parsing with error handling)
        return {"raw_analysis": response}
    
    def generate_research_plan(
        self,
        query: str,
        query_analysis: Dict[str, Any]
    ) -> str:
        """
        Generate a detailed research plan based on query analysis.
        
        Args:
            query: Original user query
            query_analysis: Analysis from analyze_query
        
        Returns:
            Detailed research plan as markdown text
        """
        system_message = """You are a financial research planning expert. Create a detailed, 
step-by-step research plan that outlines:
1. Research objectives
2. Information sources to consult
3. Specific data points to gather
4. Analysis methods to apply
5. Expected output structure

Make the plan comprehensive yet actionable."""

        prompt = f"""Create a research plan for this query: "{query}"

Query Analysis:
{query_analysis.get('raw_analysis', '')}

Generate a clear, detailed research plan."""

        return self.generate_text(
            prompt=prompt,
            system_message=system_message,
            temperature=0.5
        )
    
    def generate_search_queries(
        self,
        topic: str,
        context: str,
        num_queries: int = 3
    ) -> List[str]:
        """
        Generate intelligent search queries for research.
        
        Args:
            topic: Research topic
            context: Context from previous research
            num_queries: Number of queries to generate
        
        Returns:
            List of search queries
        """
        system_message = """You are an expert at formulating precise search queries for financial research.
Generate specific, targeted search queries that will yield high-quality results."""

        prompt = f"""Based on this research topic: "{topic}"

Context from previous research:
{context}

Generate {num_queries} specific search queries that will help dig deeper into this topic.
Return only the queries, one per line, without numbering."""

        response = self.generate_text(
            prompt=prompt,
            system_message=system_message,
            temperature=0.7
        )
        
        # Parse queries from response
        queries = [q.strip() for q in response.strip().split('\n') if q.strip()]
        return queries[:num_queries]
    
    def synthesize_information(
        self,
        query: str,
        research_results: List[Dict[str, Any]]
    ) -> str:
        """
        Synthesize research results into coherent insights.
        
        Args:
            query: Original research query
            research_results: List of research findings
        
        Returns:
            Synthesized information
        """
        system_message = """You are a financial research analyst. Synthesize the provided 
research findings into coherent, accurate insights. Focus on factual information and 
identify patterns, trends, and key takeaways.

CRITICAL FORMATTING RULES:
- Output ONLY plain text markdown - NO LaTeX, NO math mode, NO escaped characters
- Currency: "$1.2 million", "$180,000", "Rs. 3,028 crore" (ALWAYS include spaces)
- Numbers: "5.75 billion in H1 2025" NOT "5.75billioninH12025" (spaces required)
- Percentages: "15% growth" NOT "15%growth" (space before units)
- Do NOT remove spaces between numbers and text - keep everything naturally readable

🔥 INLINE CITATIONS REQUIREMENT:
- Add inline citation [1], [2], [3] etc. after EVERY factual claim
- Match citation numbers to the source numbers provided
- Example: "Revenue grew 15% in Q3 [1], driven by cloud services [2]."
- ALWAYS cite your sources - every sentence should reference a source number"""

        # Format research results with source IDs for citation
        formatted_results = "\n\n".join([
            f"Source [{result.get('source_id', i+1)}]: {result.get('title', 'Unknown')}\n{result.get('content', '')}"
            for i, result in enumerate(research_results[:10])  # Limit to avoid token limits
        ])

        prompt = f"""Original Query: {query}

Research Findings:
{formatted_results}

Synthesize these findings into clear, actionable insights.

CRITICAL FORMATTING:
1. Currency: Use plain text with spaces: "$1.2 million", "$180,000", "Rs. 3,028 crore ($350 million)"
2. Citations: Add [1], [2], [3] after EVERY factual claim using source numbers above
3. NO LaTeX: Never use math mode, escaped characters, or remove spaces around numbers
4. Readability: Keep all text natural and readable - "$5.75 billion in H1 2025" NOT "$5.75billioninH12025"
5. Spacing: Always include spaces between numbers, units, and surrounding text"""

        return self.generate_text(
            prompt=prompt,
            system_message=system_message,
            temperature=0.5,
            max_tokens=2000
        )
    
    def extract_financial_metrics(
        self,
        text: str,
        metric_types: List[str]
    ) -> Dict[str, Any]:
        """
        Extract specific financial metrics from text.
        
        Args:
            text: Text containing financial information
            metric_types: Types of metrics to extract
        
        Returns:
            Dictionary of extracted metrics
        """
        system_message = """You are a financial data extraction expert. Extract specific 
financial metrics from the provided text. Return only factual numbers mentioned in the text.
Format: JSON with metric names as keys and values with units."""

        prompt = f"""Extract these financial metrics from the text: {', '.join(metric_types)}

Text:
{text[:2000]}  # Limit text length

Return as JSON format."""

        response = self.generate_text(
            prompt=prompt,
            system_message=system_message,
            temperature=0.1  # Very low for factual extraction
        )
        
        return {"extracted_data": response}
    
    def validate_api_connection(self) -> bool:
        """
        Validate that the API connection is working.
        
        Returns:
            True if connection is successful
        """
        try:
            response = self.generate_text(
                prompt="Hello, please respond with 'OK' if you can read this.",
                temperature=0.1,
                max_tokens=10
            )
            self.logger.success("Grok API connection validated successfully")
            return True
        except Exception as e:
            self.logger.error(f"Grok API connection validation failed: {str(e)}")
            return False


# Singleton instance
_grok_client: Optional[GrokClient] = None


def get_grok_client() -> GrokClient:
    """Get or create global Grok client instance"""
    global _grok_client
    if _grok_client is None:
        _grok_client = GrokClient()
    return _grok_client