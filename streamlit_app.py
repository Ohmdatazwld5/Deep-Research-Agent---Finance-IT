"""
Streamlit UI for Financial Deep Research Agent
Professional web interface for running financial research queries
"""

import streamlit as st
import sys
from pathlib import Path
import os
from datetime import datetime

# Add src to path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from src.agents.orchestrator import OrchestratorAgent
from src.utils.logger import setup_logger
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(
    page_title="Financial Research Agent",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stProgress .st-bo {
        background-color: #667eea;
    }
    .research-step {
        padding: 1rem;
        border-left: 3px solid #667eea;
        margin: 0.5rem 0;
        background-color: #f8f9fa;
    }
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Initialize logger
logger = setup_logger()

# Get environment variables directly
XAI_API_KEY = os.getenv("XAI_API_KEY", "")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
GROK_MODEL = os.getenv("GROK_MODEL", "grok-2-latest")
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/financial_research.db")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
REPORT_OUTPUT_PATH = os.getenv("REPORT_OUTPUT_PATH", "./reports")
VECTOR_DB_PATH = os.getenv("VECTOR_DB_PATH", "./data/vector_db")
DEFAULT_RESEARCH_DEPTH = os.getenv("DEFAULT_RESEARCH_DEPTH", "standard")
MAX_RESEARCH_STEPS = int(os.getenv("MAX_RESEARCH_STEPS", "20"))
MIN_RESEARCH_STEPS = int(os.getenv("MIN_RESEARCH_STEPS", "8"))

# Initialize session state
if 'agent' not in st.session_state:
    try:
        st.session_state.agent = OrchestratorAgent()
        logger.info("OrchestratorAgent initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        st.session_state.agent = None

if 'research_history' not in st.session_state:
    st.session_state.research_history = []

if 'current_research' not in st.session_state:
    st.session_state.current_research = None

# Header
st.markdown("""
<div class="main-header">
    <h1>🔍 Financial Deep Research Agent</h1>
    <p>Powered by Grok AI & LangGraph | IT & Pharma Sector Specialization</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    # API Status
    st.subheader("API Status")
    if XAI_API_KEY:
        st.success("✅ Grok API Connected")
        st.caption(f"Model: {GROK_MODEL}")
    else:
        st.error("❌ Grok API Not Configured")
    
    # 🔥 NEW: Model Type Toggle
    st.divider()
    st.subheader("🧠 Model Configuration")
    
    use_reasoning = st.toggle(
        "Use Reasoning Model",
        value=True,
        help="Toggle between reasoning and non-reasoning models.\n\n" +
             "✅ Reasoning (grok-4-1-fast-reasoning): Better analysis, slower\n" +
             "⚡ Non-Reasoning (grok-2-1212): Faster responses, less depth"
    )
    
    if 'use_reasoning' not in st.session_state:
        st.session_state.use_reasoning = True
    
    if use_reasoning != st.session_state.use_reasoning:
        st.session_state.use_reasoning = use_reasoning
        st.rerun()
    
    # Show active model info
    if use_reasoning:
        st.info("🧠 Active: **grok-4-1-fast-reasoning**\n\nDeep analysis with reasoning capabilities")
    else:
        st.info("⚡ Active: **grok-2-1212**\n\nFaster responses, standard analysis")
    
    if TAVILY_API_KEY:
        st.success("✅ Tavily Search Connected")
    else:
        st.warning("⚠️ Tavily Search Not Configured")
    
    st.divider()
    
    # Research Settings
    st.subheader("Research Configuration")
    st.info(f"📊 Default Depth: {DEFAULT_RESEARCH_DEPTH}")
    st.info(f"🔢 Max Steps: {MAX_RESEARCH_STEPS}")
    st.info(f"🎯 Min Steps: {MIN_RESEARCH_STEPS}")
    
    st.divider()
    
    # Database Info
    st.subheader("Storage")
    st.caption(f"📁 Reports: {REPORT_OUTPUT_PATH}")
    st.caption(f"🗄️ Vector DB: {VECTOR_DB_PATH}")

# Main content
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🔍 New Research", 
    "📄 Report Viewer", 
    "📚 Document Upload (RAG)", 
    "📊 Analytics", 
    "🔧 Settings",
    "🕸️ GraphRAG"
])

with tab1:
    st.header("Start New Research")
    
    # Check if agent initialized
    if st.session_state.agent is None:
        st.error("⚠️ Failed to initialize agent. Please check your API keys in .env file.")
        st.info("Required: XAI_API_KEY and TAVILY_API_KEY")
        st.stop()
    
    # Research form
    with st.form("research_form"):
        query = st.text_area(
            "Enter your financial research query:",
            placeholder="Example: Analyze Infosys Q3 2024 financial performance",
            height=100
        )
        
        col1, col2, col3 = st.columns(3)
        with col1:
            depth = st.selectbox(
                "Research Depth:",
                ["quick", "standard", "deep", "comprehensive"],
                index=1
            )
        
        with col2:
            sector = st.selectbox(
                "Sector Focus (Optional):",
                ["Auto-detect", "IT", "Pharma"],
                index=0
            )
        
        with col3:
            # Model selection (synced with sidebar toggle)
            model_mode = st.selectbox(
                "Model Mode:",
                ["Reasoning (Slower)", "Fast (No Reasoning)"],
                index=0 if st.session_state.get('use_reasoning', True) else 1,
                help="Reasoning: Better analysis\nFast: Quicker results"
            )
            use_reasoning_form = "Reasoning" in model_mode
        
        submitted = st.form_submit_button("🚀 Start Research", use_container_width=True)
    
    if submitted and query:
        # ✅ CRITICAL FIX #1: STEP 2 - Generate and Show Plan FIRST (don't execute yet)
        st.session_state.use_reasoning = use_reasoning_form
        
        st.info("📋 Generating research plan...")
        
        try:
            # Generate plan (no execution)
            plan_result = st.session_state.agent.generate_and_display_plan(
                query=query,
                research_depth=depth,
                user_id="streamlit_user"
            )
            
            if plan_result['status'] == 'validation_failed':
                st.error(f"❌ Query validation failed: {plan_result['message']}")
                st.stop()
            
            if plan_result['status'] == 'use_rag_tab':
                st.warning("📄 This query should be handled in the RAG Upload tab")
                st.markdown(plan_result['message'])
                st.info("👉 Please navigate to the **'RAG Upload'** tab to use Agentic RAG for document queries")
                st.stop()
            
            # Store plan for approval
            st.session_state.pending_plan = plan_result
            st.session_state.pending_plan['use_reasoning'] = use_reasoning_form
            st.rerun()
            
        except Exception as e:
            st.error(f"Failed to generate plan: {str(e)}")
            logger.error(f"Plan generation error: {str(e)}")
            st.stop()

# ✅ STEP 2 USER APPROVAL: Show plan and wait for approval (inside tab1)
with tab1:
    if 'pending_plan' in st.session_state and st.session_state.pending_plan:
        plan_data = st.session_state.pending_plan
        
        # Check if plan was generated successfully
        if plan_data.get('status') != 'plan_generated' or 'plan' not in plan_data:
            # Handle error cases
            if plan_data.get('status') == 'error':
                st.error(f"❌ Plan generation failed: {plan_data.get('message', 'Unknown error')}")
            elif plan_data.get('status') == 'validation_failed':
                st.error(f"❌ Validation failed: {plan_data.get('message', 'Unknown error')}")
            elif plan_data.get('status') == 'use_rag_tab':
                st.warning("📄 Please use the RAG Upload tab for this query")
                st.markdown(plan_data.get('message', ''))
            else:
                st.error(f"❌ Unexpected status: {plan_data.get('status', 'unknown')}")
                st.json(plan_data)
            
            # Clear invalid plan and stop
            if st.button("🔄 Try Again"):
                del st.session_state.pending_plan
                st.rerun()
            st.stop()
        
        # Plan is valid - show it for approval
        st.success("✅ Research Plan Generated")
        st.markdown("---")
        
        # Display the plan in an expandable section
        with st.expander("📋 DETAILED RESEARCH PLAN - Review Before Execution", expanded=True):
            st.code(plan_data['plan'], language='markdown')
        
        st.markdown("---")
        
        # Approval buttons
        col1, col2, col3 = st.columns([2, 2, 2])
        
        with col1:
            if st.button("✅ Approve & Execute", type="primary", use_container_width=True):
                # Execute with approved plan
                st.session_state.current_research = {
                    'query': plan_data['query'],
                    'depth': plan_data['research_depth'],
                    'sector': plan_data['sector'],
                    'use_reasoning': plan_data['use_reasoning'],
                    'status': 'running',
                    'start_time': datetime.now(),
                    'plan_approved': True
                }
                
                model_name = "grok-4-1-fast-reasoning" if plan_data['use_reasoning'] else "grok-2-1212"
                st.info(f"🧠 Using model: **{model_name}**")
                
                with st.spinner("🔬 Executing approved research plan..."):
                    result = st.session_state.agent.route_query(
                        query=plan_data['query'],
                        research_depth=plan_data['research_depth'],
                        use_reasoning=plan_data['use_reasoning']
                    )
                    
                    st.session_state.current_research['status'] = 'completed'
                    st.session_state.current_research['result'] = result
                    st.session_state.current_research['end_time'] = datetime.now()
                    st.session_state.research_history.append(st.session_state.current_research)
                    
                    # Clear pending plan
                    del st.session_state.pending_plan
                    st.rerun()
        
        with col2:
            modify_scope = st.button("🔄 Modify Scope", use_container_width=True)
            if modify_scope:
                st.info("💡 Please submit a new query with modified scope above")
                del st.session_state.pending_plan
                st.rerun()
        
        with col3:
            if st.button("❌ Cancel", use_container_width=True):
                del st.session_state.pending_plan
                st.rerun()
        
        st.stop()  # Don't show rest of UI while plan is pending

    # Display results if research completed
    if st.session_state.get('current_research') and st.session_state.current_research.get('status') == 'completed':
        result = st.session_state.current_research['result']
        
        if result:
            # Show results
            st.success("✅ Research completed successfully!")
            st.subheader("📊 Research Results")
            
            # Get metrics from result
            total_steps = 0
            sources_used = 0
                    
            if isinstance(result, dict):
                if 'final_report' in result:
                    total_steps = result.get('total_steps', 0)
                    sources_used = len(result.get('sources', []))
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Research Steps", total_steps)
        with col2:
            st.metric("Data Sources", sources_used)
        with col3:
            duration = (st.session_state.current_research['end_time'] - 
                       st.session_state.current_research['start_time']).total_seconds()
            st.metric("Duration", f"{duration:.1f}s")
        
        # Display report
        if isinstance(result, dict):
            # Try multiple possible keys for report content
            report_content = None
            for key in ['final_report', 'report', 'content', 'generated_report']:
                if key in result and result[key] and isinstance(result[key], str):
                    report_content = result[key]
                    break
            
            # Also check if report is nested in the result
            if not report_content and 'result' in result:
                nested = result['result']
                if isinstance(nested, dict):
                    for key in ['final_report', 'report', 'content']:
                        if key in nested and nested[key] and isinstance(nested[key], str):
                            report_content = nested[key]
                            break
            
            # Check if report content is valid
            if report_content and isinstance(report_content, str) and len(report_content) > 50:
                st.markdown("### 📝 Generated Report")
                st.markdown(report_content)
                
                # Save report to file
                reports_dir = Path(REPORT_OUTPUT_PATH)
                reports_dir.mkdir(parents=True, exist_ok=True)
                
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                report_filename = f"research_{timestamp}.md"
                report_path = reports_dir / report_filename
                
                with open(report_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                
                st.info(f"📄 Report saved to: `{report_path}`")
                
                # Download button
                st.download_button(
                    label="⬇️ Download Report",
                    data=report_content,
                    file_name=report_filename,
                    mime="text/markdown",
                    key="download_new_report"
                )
            else:
                st.warning("⚠️ Report generated but content is empty or too short")
                st.write("**Available keys in result:**", list(result.keys()) if isinstance(result, dict) else type(result))
                
                # Try to display what we have
                if isinstance(result, dict):
                    # Show research steps if available
                    if 'research_steps' in result:
                        st.markdown("### 📋 Research Steps Executed")
                        for step in result.get('research_steps', [])[:10]:
                            if isinstance(step, dict):
                                st.markdown(f"- **Step {step.get('step_number', '?')}** ({step.get('step_type', 'unknown')}): {step.get('description', '')[:100]}")
                    
                    # Show raw result for debugging
                    with st.expander("🔍 Raw Result (Debug)"):
                        st.json(result)
        else:
            st.warning("Research completed but no report was generated.")
            st.json(result)
        
        # ============== INTEGRATED: ADVANCED ANALYSIS TOOLS ==============
        st.divider()
        st.subheader("🔬 Advanced Analysis Tools")
        st.caption("Take your research further with these powerful analysis features")
        
        adv_col1, adv_col2 = st.columns(2)
        
        # ---- HYPOTHESIS VALIDATOR ----
        with adv_col1:
            with st.expander("🔬 Validate a Hypothesis", expanded=False):
                st.markdown("""
                **Test your investment thesis against the research findings.**
                
                This tool validates hypotheses against the research evidence.
                """)
                
                hypothesis = st.text_area(
                    "Enter your hypothesis:",
                    placeholder="Example: AI automation will reduce IT services margins by 10-15%",
                    height=80,
                    key="hypothesis_input"
                )
                
                if st.button("🔬 Validate Hypothesis", key="validate_hypothesis_btn"):
                    if hypothesis:
                        with st.spinner("🔬 Validating hypothesis..."):
                            try:
                                h_result = st.session_state.agent.validate_hypothesis(
                                    hypothesis=hypothesis,
                                    research_depth="standard"
                                )
                                
                                if h_result.get('status') == 'completed':
                                    st.success("✅ Validation Complete!")
                                    
                                    # Summary metrics
                                    strength = h_result.get('hypothesis_strength', 'Inconclusive')
                                    strength_color = {"Strong": "🟢", "Moderate": "🟡", "Weak": "🔴"}.get(strength, "⚪")
                                    
                                    m1, m2, m3 = st.columns(3)
                                    with m1:
                                        st.metric("Strength", f"{strength_color} {strength}")
                                    with m2:
                                        st.metric("Confidence", f"{h_result.get('confidence_score', 0):.0%}")
                                    with m3:
                                        st.metric("Verdict", h_result.get('verdict', 'Unknown'))
                                    
                                    # Supporting evidence
                                    supporting = h_result.get('supporting_evidence', [])
                                    if supporting:
                                        st.markdown("**✅ Supporting Evidence:**")
                                        for ev in supporting[:3]:
                                            st.caption(f"• {ev.get('claim', 'N/A')[:80]}...")
                                    
                                    # Contradicting evidence
                                    contradicting = h_result.get('contradicting_evidence', [])
                                    if contradicting:
                                        st.markdown("**❌ Contradicting Evidence:**")
                                        for ev in contradicting[:3]:
                                            st.caption(f"• {ev.get('claim', 'N/A')[:80]}...")
                                    
                                    # Recommendation
                                    if h_result.get('recommendation'):
                                        st.info(f"💡 {h_result['recommendation']}")
                                    
                                    # Download full report
                                    if h_result.get('report'):
                                        st.download_button(
                                            "⬇️ Download Full Report",
                                            h_result['report'],
                                            file_name=f"hypothesis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
                                            mime="text/markdown",
                                            key="download_hypothesis"
                                        )
                                else:
                                    st.warning(f"⚠️ {h_result.get('message', 'Insufficient evidence')}")
                            except Exception as e:
                                st.error(f"❌ Error: {str(e)}")
                    else:
                        st.warning("Please enter a hypothesis to validate.")
        
        # ---- CLAIM TRACEABILITY ----
        with adv_col2:
            with st.expander("📋 Trace Claims to Evidence", expanded=False):
                st.markdown("""
                **Every claim is auditable. Solve the hallucination trust problem.**
                
                Analyze the research report and trace each claim to its source.
                """)
                
                if st.button("📋 Analyze Report Claims", key="trace_claims_btn"):
                    report_content = result.get('final_report') or result.get('report', '')
                    sources = result.get('sources', [])
                    
                    if report_content:
                        with st.spinner("📋 Extracting and tracing claims..."):
                            try:
                                trace_result = st.session_state.agent.extract_claim_traceability(
                                    report_content=report_content,
                                    sources=sources
                                )
                                
                                if trace_result.get('success'):
                                    st.success("✅ Claim Analysis Complete!")
                                    
                                    # Grade display
                                    score = trace_result.get('overall_traceability_score', 0)
                                    grade = trace_result.get('traceability_grade', 'Unknown')
                                    grade_color = "🟢" if score >= 0.7 else "🟡" if score >= 0.5 else "🔴"
                                    
                                    st.markdown(f"### {grade_color} Traceability Grade: {grade}")
                                    
                                    # Metrics
                                    m1, m2, m3 = st.columns(3)
                                    with m1:
                                        st.metric("Total Claims", trace_result.get('total_claims', 0))
                                    with m2:
                                        st.metric("✅ Verified", trace_result.get('verified_claims', 0))
                                    with m3:
                                        st.metric("❌ Unverified", trace_result.get('unverified_claims', 0))
                                    
                                    # Progress bar - SAFE division
                                    total = trace_result.get('total_claims', 0)
                                    verified = trace_result.get('verified_claims', 0)
                                    
                                    # Only show progress if we have claims
                                    if total > 0:
                                        verification_rate = (verified / total) * 100
                                        st.progress(verified / total, 
                                                   text=f"Verification Rate: {verification_rate:.0f}%")
                                    else:
                                        st.warning("⚠️ No claims were extracted from the report. The report may be empty or contain no factual claims.")
                                    
                                    # Show claims summary
                                    claims = trace_result.get('claims', [])
                                    if claims:
                                        st.markdown("**Top Claims:**")
                                        for claim in claims[:5]:
                                            status = claim.get('verification_status', 'unknown')
                                            emoji = {'verified': '✅', 'partial': '🟡', 'unverified': '❌'}.get(status, '⚪')
                                            st.caption(f"{emoji} {claim.get('claim_text', '')[:70]}...")
                                    
                                    # Thinking process
                                    if trace_result.get('thinking_process'):
                                        with st.expander("🤔 See Analysis Process"):
                                            st.markdown(trace_result['thinking_process'])
                                else:
                                    st.error(f"❌ Analysis failed: {trace_result.get('error', 'Unknown error')}")
                            except Exception as e:
                                st.error(f"❌ Error: {str(e)}")
                    else:
                        st.warning("No report content available to analyze.")

with tab2:
    st.header("📄 Report Viewer")
    
    # List reports from reports directory
    reports_dir = Path(REPORT_OUTPUT_PATH)
    if reports_dir.exists():
        reports = list(reports_dir.glob("*.md"))
        
        if reports:
            st.info(f"Found {len(reports)} reports")
            
            # Sort by modification time (newest first)
            reports.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Select report
            selected_report = st.selectbox(
                "Select a report:",
                reports,
                format_func=lambda x: f"{x.stem} ({datetime.fromtimestamp(x.stat().st_mtime).strftime('%Y-%m-%d %H:%M')})"
            )
            
            if selected_report:
                # Read and display
                with open(selected_report, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                st.markdown(content)
                
                # Download button
                st.download_button(
                    label="⬇️ Download Report",
                    data=content,
                    file_name=selected_report.name,
                    mime="text/markdown",
                    key=f"download_{selected_report.stem}"
                )
        else:
            st.info("No reports found. Run a research query first!")
    else:
        st.warning(f"Reports directory not found: {reports_dir}")
        # Create directory
        reports_dir.mkdir(parents=True, exist_ok=True)
        st.success(f"✅ Created reports directory: {reports_dir}")

with tab3:
    st.header("🐋 Qwen 3 Local RAG Reasoning Agent")
    
    # Model info boxes
    st.info("**Qwen3:** The latest generation of large language models in Qwen series, offering a comprehensive suite of dense and mixture-of-experts (MoE) models.")
    st.info("**Gemma 3:** These models are multimodal—processing text and images—and feature a 128K context window with support for over 140 languages.")
    
    # Initialize Qwen RAG session state
    if 'qwen_model_version' not in st.session_state:
        st.session_state.qwen_model_version = "qwen3:1.7b"
    if 'qwen_rag_enabled' not in st.session_state:
        st.session_state.qwen_rag_enabled = True
    if 'qwen_similarity_threshold' not in st.session_state:
        st.session_state.qwen_similarity_threshold = 0.7
    if 'qwen_use_web_search' not in st.session_state:
        st.session_state.qwen_use_web_search = False
    if 'qwen_exa_api_key' not in st.session_state:
        st.session_state.qwen_exa_api_key = ""
    if 'qwen_force_web_search' not in st.session_state:
        st.session_state.qwen_force_web_search = False
    if 'qwen_chat_history' not in st.session_state:
        st.session_state.qwen_chat_history = []
    
    # Sidebar configuration in the main area (since we're in a tab)
    st.markdown("### ⚙️ Configuration")
    
    config_col1, config_col2 = st.columns(2)
    
    with config_col1:
        # Model selection
        model_help = """
- qwen3:1.7b: Lighter model (MoE)
- gemma3:1b: More capable but requires better GPU/RAM (32k context window)
- gemma3:4b: More capable and MultiModal (Vision) (128k context window)
- deepseek-r1:1.5b: DeepSeek reasoning model
- qwen3:8b: More capable but requires better GPU/RAM

Choose based on your hardware capabilities.
"""
        st.session_state.qwen_model_version = st.selectbox(
            "🧠 Select Model Version",
            options=["qwen3:1.7b", "gemma3:1b", "gemma3:4b", "deepseek-r1:1.5b", "qwen3:8b"],
            help=model_help,
            key="model_selector"
        )
        st.caption("Run: `ollama pull qwen3:1.7b`")
        
        # RAG Mode Toggle
        st.session_state.qwen_rag_enabled = st.toggle("📚 Enable RAG Mode", value=st.session_state.qwen_rag_enabled, key="rag_toggle")
        
        if st.button("✨ Clear Chat", key="clear_chat_btn"):
            st.session_state.qwen_chat_history = []
            st.rerun()
    
    with config_col2:
        if st.session_state.qwen_rag_enabled:
            st.session_state.qwen_similarity_threshold = st.slider(
                "🔬 Similarity Threshold",
                min_value=0.0,
                max_value=1.0,
                value=0.7,
                step=0.05,
                help="Lower values will return more documents but might be less relevant.",
                key="similarity_slider"
            )
        
        # Web Search Configuration
        st.session_state.qwen_use_web_search = st.checkbox(
            "🌍 Enable Web Search Fallback",
            value=st.session_state.qwen_use_web_search,
            key="web_search_checkbox"
        )
        
        if st.session_state.qwen_use_web_search:
            st.session_state.qwen_exa_api_key = st.text_input(
                "Exa AI API Key",
                type="password",
                value=st.session_state.qwen_exa_api_key,
                help="Required for web search fallback",
                key="exa_key_input"
            )
            
            st.session_state.qwen_force_web_search = st.checkbox(
                "Force Web Search",
                value=st.session_state.qwen_force_web_search,
                help="Always use web search instead of documents",
                key="force_web_checkbox"
            )
    
    st.divider()
    
    # Document upload section
    if st.session_state.qwen_rag_enabled:
        st.markdown("### 📤 Upload Documents or URLs for RAG")
        
        upload_tab1, upload_tab2 = st.tabs(["📄 Upload PDFs", "🌐 Add URLs"])
        
        with upload_tab1:
            uploaded_files = st.file_uploader(
                "Choose PDF files to upload",
                type=['pdf'],
                accept_multiple_files=True,
                help="Upload annual reports, financial statements, or investor presentations (auto-indexed)",
                key="pdf_uploader"
            )
            
            # Auto-process uploaded files
            if uploaded_files:
                # Track processed files in session state
                if 'processed_files' not in st.session_state:
                    st.session_state.processed_files = set()
                
                # Get list of new files
                current_files = {f.name for f in uploaded_files}
                new_files = [f for f in uploaded_files if f.name not in st.session_state.processed_files]
                
                if new_files:
                    try:
                        from src.services.qwen_rag_service import get_qwen_rag_service, QwenRAGConfig, PHI_AVAILABLE, LANGCHAIN_AVAILABLE, get_import_errors, reset_qwen_rag_service
                        
                        # Check if dependencies are available
                        if not PHI_AVAILABLE or not LANGCHAIN_AVAILABLE:
                            import_errors = get_import_errors()
                            st.error("❌ Missing dependencies detected:")
                            for err in import_errors:
                                st.error(f"  • {err}")
                            st.code("pip install phidata langchain-chroma langchain-huggingface langchain-text-splitters beautifulsoup4", language="bash")
                            st.stop()
                        
                        # Reset service to ensure fresh instance
                        if 'qwen_rag_initialized' not in st.session_state:
                            reset_qwen_rag_service()
                            st.session_state.qwen_rag_initialized = True
                        
                        # Initialize service with current config
                        config = QwenRAGConfig(
                            model_version=st.session_state.qwen_model_version,
                            similarity_threshold=st.session_state.qwen_similarity_threshold,
                            use_web_search=st.session_state.qwen_use_web_search,
                            exa_api_key=st.session_state.qwen_exa_api_key if st.session_state.qwen_use_web_search else None
                        )
                        qwen_rag = get_qwen_rag_service(config)
                        
                        progress_bar = st.progress(0)
                        status_text = st.empty()
                        all_chunks = []
                        
                        for idx, uploaded_file in enumerate(new_files):
                            status_text.text(f"⚡ Auto-indexing {uploaded_file.name}...")
                            chunks = qwen_rag.process_pdf_bytes(uploaded_file.read(), uploaded_file.name)
                            all_chunks.extend(chunks)
                            progress_bar.progress((idx + 1) / len(new_files))
                        
                        # Create vector store
                        status_text.text("Creating vector store...")
                        if qwen_rag.create_vector_store(all_chunks):
                            st.success(f"✅ Auto-indexed {len(new_files)} PDFs ({len(all_chunks)} chunks)")
                            # Update processed files
                            st.session_state.processed_files.update({f.name for f in new_files})
                        else:
                            st.error("❌ Failed to create vector store")
                        
                        status_text.empty()
                        progress_bar.empty()
                        
                    except ImportError as e:
                        error_msg = str(e)
                        if "phidata" in error_msg or "phi" in error_msg:
                            st.error("❌ phidata package not found in current Python environment")
                        elif "langchain" in error_msg:
                            st.error("❌ langchain packages missing")
                        else:
                            st.error(f"❌ Missing dependencies: {error_msg}")
                        
                        # Show environment info for debugging
                        with st.expander("🔍 Debug Info"):
                            import sys
                            st.code(f"Python executable: {sys.executable}")
                            st.code(f"Python path: {sys.path[:3]}...")  # First 3 paths
                        
                        st.code("pip install phidata langchain-qdrant qdrant-client ollama langchain-text-splitters beautifulsoup4", language="bash")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
                        logger.error(f"Qwen RAG PDF processing error: {e}", exc_info=True)
                else:
                    st.info(f"📚 {len(uploaded_files)} file(s) already indexed")
        
        with upload_tab2:
            url_input = st.text_input("Enter URL to process (press Enter to auto-index)", key="url_input")
            
            # Track processed URLs
            if 'processed_urls' not in st.session_state:
                st.session_state.processed_urls = set()
            
            # Auto-process when URL is entered
            if url_input and url_input not in st.session_state.processed_urls:
                try:
                    from src.services.qwen_rag_service import get_qwen_rag_service, QwenRAGConfig
                    
                    config = QwenRAGConfig(
                        model_version=st.session_state.qwen_model_version,
                        similarity_threshold=st.session_state.qwen_similarity_threshold,
                        use_web_search=st.session_state.qwen_use_web_search,
                        exa_api_key=st.session_state.qwen_exa_api_key if st.session_state.qwen_use_web_search else None
                    )
                    qwen_rag = get_qwen_rag_service(config)
                    
                    with st.spinner(f"⚡ Auto-indexing {url_input}..."):
                        chunks = qwen_rag.process_web(url_input)
                        if chunks and qwen_rag.create_vector_store(chunks):
                            st.success(f"✅ Auto-indexed URL ({len(chunks)} chunks)")
                            st.session_state.processed_urls.add(url_input)
                        else:
                            st.error("❌ Failed to process URL")
                            
                except ImportError as e:
                    error_msg = str(e)
                    if "phidata" in error_msg or "phi" in error_msg:
                        st.error("❌ phidata package not found in current Python environment")
                    else:
                        st.error(f"❌ Missing dependencies: {error_msg}")
                    st.code("pip install phidata langchain-qdrant qdrant-client ollama langchain-text-splitters beautifulsoup4", language="bash")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    logger.error(f"Qwen RAG URL processing error: {e}", exc_info=True)
            elif url_input:
                st.info(f"📚 URL already indexed: {url_input}")
        
        st.divider()
    
    # Chat interface
    st.markdown("### 💬 Chat Interface")
    
    # Display chat history
    for message in st.session_state.qwen_chat_history:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant" and message.get("thinking"):
                with st.expander("🤔 See thinking process"):
                    st.markdown(message["thinking"])
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about your documents...", key="qwen_chat_input"):
        # Add user message
        st.session_state.qwen_chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        # Generate response
        try:
            from src.services.qwen_rag_service import get_qwen_rag_service, QwenRAGConfig
            
            config = QwenRAGConfig(
                model_version=st.session_state.qwen_model_version,
                similarity_threshold=st.session_state.qwen_similarity_threshold,
                use_web_search=st.session_state.qwen_use_web_search,
                exa_api_key=st.session_state.qwen_exa_api_key if st.session_state.qwen_use_web_search else None
            )
            qwen_rag = get_qwen_rag_service(config)
            
            with st.spinner("🤖 Thinking..."):
                result = qwen_rag.query(
                    query=prompt,
                    use_web_search_fallback=st.session_state.qwen_use_web_search and not st.session_state.qwen_force_web_search,
                    force_web_search=st.session_state.qwen_force_web_search
                )
                
                if result["success"]:
                    # Add assistant message
                    st.session_state.qwen_chat_history.append({
                        "role": "assistant",
                        "content": result["response"],
                        "thinking": result.get("thinking_process"),
                        "query": prompt  # Save query for feedback
                    })
                    
                    # Display response
                    with st.chat_message("assistant"):
                        if result.get("thinking_process"):
                            with st.expander("🤔 See thinking process"):
                                st.markdown(result["thinking_process"])
                        st.markdown(result["response"])
                        
                        # NEW: User feedback buttons
                        col1, col2, col3 = st.columns([1, 1, 6])
                        with col1:
                            if st.button("👍 Helpful", key=f"helpful_{len(st.session_state.qwen_chat_history)}"):
                                qwen_rag.save_user_feedback(prompt, result["response"], "positive")
                                st.success("Thanks for your feedback!")
                        with col2:
                            if st.button("👎 Not Helpful", key=f"not_helpful_{len(st.session_state.qwen_chat_history)}"):
                                qwen_rag.save_user_feedback(prompt, result["response"], "negative")
                                st.info("Thanks! We'll use this to improve.")
                    
                    # Show source info with NEW similarity scores
                    source_type = result.get("source_type", "none")
                    num_sources = result.get("num_sources", 0)
                    
                    if source_type == "documents" and num_sources > 0:
                        st.info(f"📊 Used {num_sources} documents from your uploaded files")
                        with st.expander("🔍 See document sources (with similarity scores)"):
                            for i, doc in enumerate(result.get("sources", []), 1):
                                # NEW: Show similarity scores
                                score = doc.get("score", 0) if isinstance(doc, dict) else getattr(doc, "score", 0)
                                semantic_score = doc.get("semantic_score", score) if isinstance(doc, dict) else score
                                bm25_score = doc.get("bm25_score", 0) if isinstance(doc, dict) else 0
                                
                                metadata = doc.get("metadata", {}) if isinstance(doc, dict) else getattr(doc, "metadata", {})
                                source_name = metadata.get("source", metadata.get("file_name", "unknown"))
                                
                                # Display with color-coded scores
                                score_color = "🟢" if score > 0.7 else "🟡" if score > 0.5 else "🔴"
                                st.markdown(f"**{score_color} Source {i}:** {source_name}")
                                
                                # Show detailed scores
                                if bm25_score > 0:
                                    st.markdown(f"  - **Hybrid Score:** {score:.2%} (Semantic: {semantic_score:.2%}, Keyword: {bm25_score:.2%})")
                                else:
                                    st.markdown(f"  - **Similarity Score:** {score:.2%}")
                                
                                content = doc.get("content", doc.get("page_content", "")) if isinstance(doc, dict) else getattr(doc, "page_content", "")
                                st.write(f"  {content[:200]}...")
                                st.divider()
                    elif source_type == "web_search":
                        st.info("ℹ️ Used web search results")
                    elif source_type == "knowledge":
                        st.info("ℹ️ Answered using model knowledge (no relevant documents found)")
                else:
                    st.error(f"❌ {result['response']}")
                    
        except ImportError as e:
            error_msg = str(e)
            if "phidata" in error_msg or "phi" in error_msg:
                st.error("❌ phidata package not found in current Python environment")
            else:
                st.error(f"❌ Missing dependencies: {error_msg}")
            
            # Show debug info
            with st.expander("🔍 Debug Info - Click to see Python environment"):
                import sys
                st.text(f"Python executable: {sys.executable}")
                st.text(f"Running from venv: {'venv' in sys.executable}")
            
            with st.expander("📋 Full Setup Instructions"):
                st.markdown("""
                **Step 1: Install Python packages**
                ```bash
                pip install phidata langchain-qdrant qdrant-client ollama langchain-text-splitters beautifulsoup4
                ```
                
                **Step 2: Install Ollama**
                ```bash
                curl -fsSL https://ollama.ai/install.sh | sh
                ollama pull qwen3:1.7b
                ```
                
                **Step 3: Start Qdrant**
                ```bash
                docker run -d -p 6333:6333 qdrant/qdrant
                ```
                
                **Step 4: Restart Streamlit from venv**
                ```bash
                venv\\Scripts\\streamlit.exe run streamlit_app.py --server.port 8502
                ```
                """)
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
            logger.error(f"Qwen RAG query error: {e}", exc_info=True)
    else:
        if not st.session_state.qwen_rag_enabled:
            st.warning("You can directly talk to Qwen and Gemma models locally! Toggle the RAG mode to upload documents!")
    
    # RAG Statistics
    st.divider()
    st.markdown("### 📊 RAG Database Statistics")
    try:
        from src.services.qwen_rag_service import get_qwen_rag_service, QwenRAGConfig
        
        config = QwenRAGConfig(
            model_version=st.session_state.qwen_model_version,
            similarity_threshold=st.session_state.qwen_similarity_threshold
        )
        qwen_rag = get_qwen_rag_service(config)
        stats = qwen_rag.get_stats()
        
        stats_col1, stats_col2, stats_col3 = st.columns(3)
        with stats_col1:
            st.metric("Total Documents", stats.get("total_documents", 0))
        with stats_col2:
            st.metric("Vector Count", stats.get("vector_count", 0))
        with stats_col3:
            st.metric("Status", stats.get("status", "unknown").title())
        
        st.caption(f"Collection: {stats.get('collection_name', 'N/A')} | Model: {stats.get('model', 'N/A')}")
        
        # NEW: Feedback statistics
        try:
            feedback_stats = qwen_rag.get_feedback_stats()
            if feedback_stats.get("total", 0) > 0:
                st.markdown("### 📊 User Feedback")
                fcol1, fcol2, fcol3, fcol4 = st.columns(4)
                with fcol1:
                    st.metric("Total Ratings", feedback_stats.get("total", 0))
                with fcol2:
                    st.metric("👍 Positive", feedback_stats.get("positive", 0))
                with fcol3:
                    st.metric("👎 Negative", feedback_stats.get("negative", 0))
                with fcol4:
                    st.metric("Satisfaction", f"{feedback_stats.get('satisfaction_rate', 0)}%")
        except:
            pass
        
        if st.button("🗑️ Clear Database", key="clear_db_btn"):
            if qwen_rag.clear_collection():
                # Reset tracking
                st.session_state.processed_files = set()
                st.session_state.processed_urls = set()
                st.success("✅ Database cleared successfully")
                st.rerun()
            else:
                st.error("❌ Failed to clear database")
                
    except ImportError:
        st.warning("⚠️ Qwen RAG service not available.")
        with st.expander("🔍 Debug Info"):
            import sys
            st.text(f"Python: {sys.executable}")
            st.text(f"Using venv: {'venv' in sys.executable}")
            if 'venv' not in sys.executable:
                st.error("❌ Not running from virtual environment!")
                st.info("💡 Restart with: venv\\\\Scripts\\\\streamlit.exe run streamlit_app.py --server.port 8502")
    except Exception as e:
        st.error(f"❌ Error getting stats: {str(e)}")

    # Document upload section within tab5
    st.divider()
    st.markdown("""
    Upload financial documents to enhance research quality:
    - 📊 Annual reports (PDF, TXT, DOCX)
    - 💰 Financial statements
    - 📈 Investor presentations
    - 📋 Earnings transcripts
    
    **Documents will be processed and indexed for intelligent retrieval during research.**
    """)
    
    # File uploader
    st.subheader("Upload Financial Documents")
    uploaded_files = st.file_uploader(
        "Choose files to upload",
        type=['pdf', 'txt', 'docx', 'xlsx', 'xls', 'csv'],  # NEW: Added Excel/CSV
        accept_multiple_files=True,
        help="Upload annual reports, financial statements, Excel spreadsheets, or investor presentations"
    )
    
    if uploaded_files:
        st.info(f"📁 {len(uploaded_files)} file(s) selected - Auto-indexing enabled")
        
        # Automatic indexing when files are uploaded
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Create uploads directory
        uploads_dir = Path("./data/uploads")
        uploads_dir.mkdir(parents=True, exist_ok=True)
        
        success_count = 0
        
        for idx, uploaded_file in enumerate(uploaded_files):
            try:
                # Save file
                file_path = uploads_dir / uploaded_file.name
                with open(file_path, 'wb') as f:
                    f.write(uploaded_file.getbuffer())
                
                status_text.text(f"Processing {uploaded_file.name}...")
                
                # Import Agentic RAG service for semantic chunking
                from src.services.agentic_rag_service import get_agentic_rag_service
                agentic_rag = get_agentic_rag_service()
                
                # Read file content
                if file_path.suffix.lower() == '.txt':
                    with open(file_path, 'r', encoding='utf-8') as f:
                        text = f.read()
                elif file_path.suffix.lower() == '.pdf':
                    from pypdf import PdfReader
                    reader = PdfReader(file_path)
                    text = '\n'.join([page.extract_text() for page in reader.pages])
                elif file_path.suffix.lower() in ['.doc', '.docx']:
                    from docx import Document
                    doc = Document(file_path)
                    text = '\n'.join([para.text for para in doc.paragraphs])
                else:
                    text = None
                
                # Ingest with semantic chunking
                if text:
                    doc_ids = agentic_rag.ingest_document_with_semantic_chunking(
                        text=text,
                        source=str(file_path),
                        metadata={'filename': file_path.name, 'file_type': file_path.suffix}
                    )
                    result = len(doc_ids) > 0
                else:
                    result = False
                
                if result:
                    success_count += 1
                    st.success(f"✅ {uploaded_file.name} indexed successfully")
                else:
                    st.warning(f"⚠️ {uploaded_file.name} failed to process")
                
                # Update progress
                progress_bar.progress((idx + 1) / len(uploaded_files))
                
            except Exception as e:
                st.error(f"❌ Error processing {uploaded_file.name}: {str(e)}")
                logger.error(f"Document upload error: {e}", exc_info=True)
        
        status_text.text("")
        st.success(f"✅ Processed {success_count}/{len(uploaded_files)} documents")
    
    st.divider()
    
    # Agentic RAG Query Section
    st.subheader("🤖 Agentic RAG - Intelligent Document Search")
    st.markdown("""
    Ask questions from your uploaded documents using **advanced Agentic RAG**:
    - 🔄 **Multi-stage retrieval** (broad → focused → validation)
    - 🤖 **ReAct iterations** (keeps searching until confident)
    - ⚖️ **Contrastive search** (finds supporting + opposing evidence)
    - 📊 **Confidence scoring** (know when to trust results)
    """)
    
    # Example queries
    with st.expander("💡 Example Queries"):
        st.markdown("""
        **For Annual Reports:**
        - "What was the R&D expenditure in Q3 2024?"
        - "Compare revenue growth between Q2 and Q3"
        - "What are the key risks mentioned in the report?"
        
        **For Financial Statements:**
        - "What is the debt-to-equity ratio?"
        - "Are operating margins improving or declining?"
        - "What are the main cost drivers?"
        
        **For Earnings Transcripts:**
        - "What did the CEO say about future guidance?"
        - "Are there concerns about market conditions?"
        - "What questions did analysts ask?"
        """)
    
    # Initialize session state for conversational flow
    if 'rag_refined_query' not in st.session_state:
        st.session_state.rag_refined_query = None
    if 'rag_show_clarifications' not in st.session_state:
        st.session_state.rag_show_clarifications = False
    if 'rag_auto_search' not in st.session_state:
        st.session_state.rag_auto_search = False
    
    rag_query = st.text_input(
        "Ask a question about your documents:",
        placeholder="Example: What was the R&D expenditure in Q3?",
        key="rag_query_input"
    )
    
    # Reset refined query if user modifies the input
    if 'rag_previous_query' not in st.session_state:
        st.session_state.rag_previous_query = rag_query
    
    if rag_query != st.session_state.rag_previous_query:
        st.session_state.rag_refined_query = None
        st.session_state.rag_show_clarifications = False
        st.session_state.rag_auto_search = False
        st.session_state.rag_previous_query = rag_query
    
    # Show clarification suggestions if vague query detected AND no refined query yet
    if rag_query and st.session_state.rag_show_clarifications and not st.session_state.rag_refined_query:
        from src.services.agentic_rag_service import get_agentic_rag_service
        agentic_rag = get_agentic_rag_service()
        is_vague, suggestions = agentic_rag.detect_vague_query(rag_query)
        if is_vague:
            st.warning("🤔 Your query seems vague. Please select a more specific question:")
            st.markdown("**Suggested clarifications:**")
            cols = st.columns(2)
            clarified = False
            for idx, suggestion in enumerate(suggestions):
                col = cols[idx % 2]
                if col.button(f"📌 {suggestion}", key=f"clarify_{idx}"):
                    st.session_state.rag_refined_query = suggestion
                    st.session_state.rag_show_clarifications = False
                    st.session_state.rag_auto_search = True  # Auto-trigger search
                    clarified = True
            if st.button("❌ Skip clarification, search anyway", key="skip_clarify"):
                st.session_state.rag_refined_query = rag_query  # Use original query
                st.session_state.rag_show_clarifications = False
                st.session_state.rag_auto_search = True  # Auto-trigger search
                clarified = True
            if clarified:
                st.rerun()  # Immediately rerun to show output
            else:
                st.stop()  # Wait for user selection
    
    settings_col1, settings_col2, settings_col3 = st.columns([1, 1, 2])
    with settings_col1:
        use_react = st.checkbox("🔄 Enable ReAct", value=True, help="Iterative retrieval until confident")
    with settings_col2:
        use_contrastive = st.checkbox("⚖️ Enable Contrastive", value=True, help="Find opposing viewpoints")
    with settings_col3:
        confidence_threshold = st.slider("Confidence Threshold", 0.5, 1.0, 0.80, 0.05, help="Stop when this confident")
    
    if st.button("🔍 Search with Agentic RAG", type="primary", key="rag_search_btn") or st.session_state.rag_auto_search:
        if rag_query:
            try:
                # Reset auto-search flag
                st.session_state.rag_auto_search = False
                
                from src.services.agentic_rag_service import get_agentic_rag_service
                agentic_rag = get_agentic_rag_service()
                
                # Check if query is vague (first time only - if no refined query yet)
                if not st.session_state.rag_refined_query:
                    is_vague, suggestions = agentic_rag.detect_vague_query(rag_query)
                    if is_vague:
                        st.session_state.rag_show_clarifications = True
                        st.rerun()
                        st.stop()  # Stop execution and wait for user selection
                
                # Use refined query if available, otherwise use original
                final_query = st.session_state.rag_refined_query or rag_query
                
                # Update confidence threshold
                agentic_rag.confidence_threshold = confidence_threshold
                
                with st.spinner("🤖 Searching with Agentic RAG..."):
                    # Step 1: Retrieve documents
                    retrieval_results = agentic_rag.retrieve_with_full_pipeline(
                        query=final_query,
                        use_contrastive=use_contrastive,
                        use_react=use_react
                    )
                    
                    # Step 2: Generate synthesis
                    if retrieval_results.get('documents'):
                        # Convert dict results back to RetrievalResult objects for synthesis
                        from src.services.agentic_rag_service import RetrievalResult, EvidenceType
                        result_objects = []
                        for doc in retrieval_results['documents']:
                            result_obj = RetrievalResult(
                                content=doc['content'],
                                source=doc['source'],
                                score=doc['score'],
                                distance=doc['distance'],
                                metadata=doc['metadata'],
                                evidence_type=EvidenceType(doc['evidence_type']),
                                confidence=doc['confidence'],
                                relevance_score=doc['relevance_score'],
                                recency_score=doc.get('recency_score', 0.5),
                                quality_score=doc['quality_score']
                            )
                            result_objects.append(result_obj)
                        
                        synthesis_results = agentic_rag.generate_synthesis(
                            query=final_query,
                            results=result_objects,
                            max_paragraphs=4,
                            original_query=rag_query  # Pass original query for intent preservation
                        )
                        
                        # ✅ SYNTHESIS-FIRST PROFESSIONAL OUTPUT
                        st.markdown("---")
                        
                        # Show refined query if used
                        if st.session_state.rag_refined_query:
                            st.info(f"🔍 **Refined Query for Search:** {final_query}")
                            st.caption(f"💡 Original question: \"{rag_query}\"")
                        
                        # Header - use original query
                        st.markdown(f"### 📊 Document Analysis: {rag_query}")
                        
                        # Confidence indicator
                        conf = synthesis_results.get('confidence', 0)
                        conf_color = "🟢" if conf >= 0.8 else "🟡" if conf >= 0.6 else "🔴"
                        st.markdown(f"{conf_color} **Confidence Score:** {conf:.0%} | 📄 **Evidence Used:** {synthesis_results.get('total_evidence', 0)} documents")
                        
                        st.markdown("---")
                        
                        # Main synthesis
                        st.markdown("#### 📝 Synthesis")
                        st.markdown(synthesis_results['synthesis'])
                        
                        st.markdown("---")
                        
                        # Citations
                        if synthesis_results.get('citations'):
                            st.markdown("#### 📚 Sources")
                            for citation in synthesis_results['citations']:
                                st.markdown(f"**[{citation['number']}]** {citation['source']}")
                                st.caption(f"Quality: {citation['quality']:.2f} | Relevance: {citation['relevance']:.0%}")
                                with st.expander("View excerpt", expanded=False):
                                    st.markdown(citation['content_preview'])
                        
                        st.markdown("---")
                        
                        # Evidence breakdown (compact)
                        breakdown = synthesis_results.get('evidence_breakdown', {})
                        st.markdown("#### 📊 Evidence Composition")
                        
                        metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                        with metric_col1:
                            sup = breakdown.get('supporting', 0)
                            total = sup + breakdown.get('opposing', 0) + breakdown.get('neutral', 0)
                            st.metric("✅ Supporting", f"{sup} ({sup/total*100:.0f}%)" if total > 0 else "0")
                        with metric_col2:
                            opp = breakdown.get('opposing', 0)
                            st.metric("⚠️ Opposing", f"{opp} ({opp/total*100:.0f}%)" if total > 0 else "0")
                        with metric_col3:
                            st.metric("📚 Unique Sources", breakdown.get('unique_sources', 0))
                        with metric_col4:
                            st.metric("🔄 Iterations", retrieval_results.get('iterations', 1))
                        
                        # Optional: View raw documents
                        with st.expander("🔍 View All Retrieved Documents", expanded=False):
                            for i, doc in enumerate(retrieval_results['documents'], 1):
                                evidence_type = doc.get('evidence_type', 'neutral')
                                icon = "✅" if evidence_type == 'supporting' else "⚠️" if evidence_type == 'opposing' else "➖"
                                
                                st.markdown(f"**{icon} Document {i}** | Quality: `{doc.get('quality_score', 0):.2f}` | Relevance: `{doc.get('relevance_score', 0):.0%}`")
                                st.markdown(doc.get('content', 'No content'))
                                st.caption(f"📁 {doc.get('source', 'Unknown')}")
                                st.markdown("---")
                        
                        # Optional: ReAct reasoning chain
                        if retrieval_results.get('reasoning_chain'):
                            with st.expander("🧠 View ReAct Reasoning Process", expanded=False):
                                for step in retrieval_results['reasoning_chain']:
                                    st.markdown(f"- {step}")
                        
                        # Reset session state
                        st.session_state.rag_refined_query = None
                        st.session_state.rag_show_clarifications = False
                        
                    else:
                        st.warning("⚠️ No relevant documents found. Try uploading more documents or rephrase your query.")
                        st.session_state.rag_refined_query = None
                        st.session_state.rag_show_clarifications = False
            except Exception as e:
                st.error(f"❌ Agentic RAG query error: {str(e)}")
                logger.error(f"Agentic RAG query failed: {e}", exc_info=True)
                st.session_state.rag_refined_query = None
                st.session_state.rag_show_clarifications = False
        else:
            st.warning("Please enter a query")
    
    st.divider()
    
    # RAG Statistics
    st.subheader("📊 RAG Database Statistics")
    try:
        from src.services.rag_service import get_rag_service
        rag = get_rag_service()
        stats = rag.get_stats()
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Documents", stats.get('document_count', 0))
        with col2:
            st.metric("Collection Name", stats.get('name', 'N/A'))
        with col3:
            st.metric("Status", "✅ Active" if stats.get('document_count', 0) > 0 else "⚠️ Empty")
        
        if stats.get('document_count', 0) > 0:
            st.success("Documents are available for enhanced research retrieval")
        else:
            st.info("Upload documents above to enable RAG-enhanced research")
            
    except Exception as e:
        st.warning(f"Unable to fetch RAG stats: {str(e)}")
    
    st.divider()
    
    # Sample queries
    st.subheader("💡 RAG-Enhanced Research Tips")
    st.markdown("""
    After uploading documents, your research queries will automatically leverage the uploaded content:
    
    **Example Queries:**
    - "Compare revenue trends in the uploaded annual reports"
    - "What are the key risks mentioned in the latest investor presentations?"
    - "Analyze R&D spending across uploaded financial statements"
    - "Summarize management guidance from uploaded documents"
    
    The system will intelligently retrieve relevant sections from your documents!
    """)

with tab4:
    st.header("📊 Analytics Dashboard")
    
    if st.session_state.research_history:
        st.subheader("Research History")
        
        # Display history
        for idx, research in enumerate(reversed(st.session_state.research_history)):
            with st.expander(f"Research {len(st.session_state.research_history) - idx}: {research['query'][:50]}..."):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Status:** {research['status']}")
                    st.write(f"**Depth:** {research['depth']}")
                    st.write(f"**Started:** {research['start_time'].strftime('%Y-%m-%d %H:%M:%S')}")
                
                with col2:
                    if research.get('end_time'):
                        duration = (research['end_time'] - research['start_time']).total_seconds()
                        st.write(f"**Duration:** {duration:.1f}s")
                    if research.get('result'):
                        result = research['result']
                        if isinstance(result, dict):
                            st.write(f"**Steps:** {result.get('total_steps', 'N/A')}")
    else:
        st.info("No research history yet. Run your first query!")

with tab5:
    st.header("🔧 System Settings")
    
    st.subheader("Environment Configuration")
    
    # Display current settings (masked)
    st.code(f"""
XAI_API_KEY: {'*' * 20}{XAI_API_KEY[-10:] if XAI_API_KEY else 'Not set'}
TAVILY_API_KEY: {'*' * 20}{TAVILY_API_KEY[-10:] if TAVILY_API_KEY else 'Not set'}
GROK_MODEL: {GROK_MODEL}
DATABASE_URL: {DATABASE_URL}
LOG_LEVEL: {LOG_LEVEL}
REPORT_OUTPUT_PATH: {REPORT_OUTPUT_PATH}
VECTOR_DB_PATH: {VECTOR_DB_PATH}
DEFAULT_RESEARCH_DEPTH: {DEFAULT_RESEARCH_DEPTH}
MAX_RESEARCH_STEPS: {MAX_RESEARCH_STEPS}
MIN_RESEARCH_STEPS: {MIN_RESEARCH_STEPS}
    """)
    
    st.divider()
    
    st.subheader("System Health")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.session_state.agent:
            st.success("✅ Agent Initialized")
        else:
            st.error("❌ Agent Not Initialized")
    
    with col2:
        if reports_dir.exists():
            report_count = len(list(reports_dir.glob('*.md')))
            st.success(f"✅ Reports Directory: {report_count} reports")
        else:
            st.warning("⚠️ Reports Directory Not Found")

with tab6:
    st.header("🕸️ GraphRAG - Knowledge Graph Enhanced Retrieval")
    
    st.markdown("""
    GraphRAG enhances document retrieval by building a **knowledge graph** from your documents.
    It extracts entities (companies, people, products) and relationships to provide more intelligent search.
    """)
    
    # Import GraphRAG service
    try:
        from src.services.graph_rag_service import GraphRAGService
        
        # Initialize GraphRAG in session state
        if 'graph_rag' not in st.session_state:
            st.session_state.graph_rag = GraphRAGService(use_llm=False)  # Start without LLM for speed
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("📝 Add Document to Knowledge Graph")
            
            doc_text = st.text_area(
                "Paste document text to extract entities and relationships:",
                height=200,
                placeholder="Paste financial document text here..."
            )
            
            doc_id = st.text_input("Document ID (optional):", placeholder="e.g., annual_report_2025")
            
            use_llm = st.checkbox("Use LLM for enhanced extraction (slower but more accurate)", value=False)
            
            if st.button("🔍 Extract & Build Graph", type="primary"):
                if doc_text:
                    with st.spinner("Extracting entities and relationships..."):
                        # Use ingest_document which is the correct API
                        st.session_state.graph_rag.use_llm = use_llm
                        result = st.session_state.graph_rag.ingest_document(
                            doc_text, 
                            source=doc_id or f"doc_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                        )
                        
                        st.success(f"✅ Extracted {result.get('entities_extracted', 0)} entities and {result.get('relationships_extracted', 0)} relationships")
                        
                        # Show extracted data from knowledge graph
                        kg = st.session_state.graph_rag.knowledge_graph
                        
                        with st.expander("📊 Extracted Entities", expanded=True):
                            for entity in kg.get_all_entities()[-10:]:  # Show last 10
                                st.write(f"- **{entity['name']}** ({entity['type']})")
                        
                        with st.expander("🔗 Extracted Relationships"):
                            for rel in kg.get_all_relationships()[-10:]:  # Show last 10
                                st.write(f"- {rel['source']} → *{rel['type']}* → {rel['target']}")
                else:
                    st.warning("Please enter document text to process.")
        
        with col2:
            st.subheader("📊 Graph Statistics")
            
            kg = st.session_state.graph_rag.knowledge_graph
            stats = kg.get_stats()
            
            st.metric("Total Entities", stats.get('total_entities', 0))
            st.metric("Total Relationships", stats.get('total_relationships', 0))
            st.metric("Entity Types", len(stats.get('entity_types', {})))
            
            if stats.get('entity_types'):
                st.write("**Entity Types:**")
                for etype, count in stats.get('entity_types', {}).items():
                    if count > 0:
                        st.write(f"  - {etype}: {count}")
        
        st.divider()
        
        st.subheader("🔍 Query Knowledge Graph")
        
        query_col1, query_col2 = st.columns([3, 1])
        
        with query_col1:
            graph_query = st.text_input(
                "Enter your query:",
                placeholder="e.g., TCS, Infosys, revenue, partnership"
            )
        
        with query_col2:
            query_type = st.selectbox(
                "Query Type",
                ["Entity Search", "Relationship Search", "Graph Retrieval"]
            )
        
        if st.button("🚀 Search Graph"):
            if graph_query:
                kg = st.session_state.graph_rag.knowledge_graph
                
                with st.spinner("Searching knowledge graph..."):
                    if query_type == "Entity Search":
                        # Search for entities matching the query
                        results = kg.search_entities(graph_query)
                        if results:
                            st.write("**Found Entities:**")
                            for entity in results:
                                st.write(f"- **{entity.name}** ({entity.entity_type.value})")
                                if entity.attributes:
                                    st.json(entity.attributes)
                        else:
                            st.info("No matching entities found. Try adding more documents.")
                    
                    elif query_type == "Relationship Search":
                        results = kg.search_relationships(graph_query)
                        if results:
                            st.write("**Found Relationships:**")
                            for rel in results:
                                st.write(f"- {rel['source']} → *{rel['type']}* → {rel['target']}")
                        else:
                            st.info("No matching relationships found.")
                    
                    else:  # Graph Retrieval
                        result = st.session_state.graph_rag.retrieve(graph_query, mode="local")
                        if result.context:
                            st.write("**Retrieved Context:**")
                            st.markdown(result.context)
                            
                            if result.entities:
                                st.write("**Related Entities:**")
                                for e in result.entities[:5]:
                                    st.write(f"- {e.name} ({e.entity_type.value})")
                        else:
                            st.info("No relevant context found. Add more documents to build the graph.")
            else:
                st.warning("Please enter a query.")
        
        st.divider()
        
        st.subheader("🗺️ Graph Visualization")
        st.info("Knowledge graph visualization shows entity relationships extracted from your documents.")
        
        kg = st.session_state.graph_rag.knowledge_graph
        if kg.get_stats().get('total_entities', 0) > 0:
            # Simple text-based visualization
            st.write("**Graph Structure:**")
            entities = kg.get_all_entities()
            relationships = kg.get_all_relationships()
            
            with st.expander("📋 All Entities", expanded=False):
                for entity in entities:
                    st.write(f"- {entity['name']} ({entity['type']})")
            
            with st.expander("🔗 All Relationships", expanded=False):
                for rel in relationships:
                    st.write(f"- {rel['source']} → {rel['type']} → {rel['target']}")
        else:
            st.info("Add documents to build the knowledge graph.")
    
    except ImportError as e:
        st.error(f"GraphRAG service not available: {e}")
        st.info("Make sure the GraphRAG service is properly installed.")
    except Exception as e:
        st.error(f"Error initializing GraphRAG: {e}")

# Footer
st.divider()
st.caption("Financial Deep Research Agent | Powered by xAI Grok & LangGraph | © 2026")
