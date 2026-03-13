"""
Financial Deep Research Agent - Main Application
Production-ready entry point with CLI interface.
"""

import sys
import argparse
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agents.orchestrator import get_orchestrator
from src.config.settings import initialize_settings, get_settings
from src.utils.logger import setup_logger, get_logger
from src.models.grok_client import get_grok_client


def print_banner():
    """Print application banner"""
    banner = """
╔═══════════════════════════════════════════════════════════════════════╗
║                                                                       ║
║        Financial Deep Research Agent                                 ║
║        Powered by Grok AI & LangGraph                                ║
║                                                                       ║
║        Sector Specialization: IT & Pharma                            ║
║        Research Mode: Deep & Comprehensive                            ║
║                                                                       ║
╚═══════════════════════════════════════════════════════════════════════╝
"""
    print(banner)


def validate_environment():
    """Validate that all required environment variables are set"""
    logger = get_logger()
    settings = get_settings()
    
    logger.info("Validating environment configuration...")
    
    try:
        # Validate settings
        settings.validate()
        
        # Test Grok API connection
        grok = get_grok_client()
        if grok.validate_api_connection():
            logger.success("✓ Grok API connection successful")
        else:
            logger.error("✗ Grok API connection failed")
            return False
        
        logger.success("✓ Environment validation passed")
        return True
        
    except Exception as e:
        logger.error(f"✗ Environment validation failed: {str(e)}")
        logger.error("\nPlease ensure:")
        logger.error("1. .env file exists with XAI_API_KEY set")
        logger.error("2. At least one search provider is configured (Tavily/SerpAPI/DuckDuckGo)")
        logger.error("3. All required directories are accessible")
        return False


def run_interactive_mode():
    """Run in interactive mode with continuous queries"""
    logger = get_logger()
    orchestrator = get_orchestrator()
    
    print("\n" + "="*80)
    print("INTERACTIVE MODE")
    print("="*80)
    print("\nEnter your financial research queries. Type 'exit' or 'quit' to stop.")
    print("Research depth options: quick, standard, deep, comprehensive")
    print("="*80 + "\n")
    
    while True:
        try:
            # Get query from user
            query = input("\n🔍 Enter your research query: ").strip()
            
            if not query:
                continue
            
            if query.lower() in ['exit', 'quit', 'q']:
                logger.info("Exiting interactive mode")
                print("\n👋 Thank you for using Financial Deep Research Agent!\n")
                break
            
            # Get research depth
            depth_input = input("📊 Research depth (quick/standard/deep/comprehensive) [deep]: ").strip()
            research_depth = depth_input if depth_input in ['quick', 'standard', 'deep', 'comprehensive'] else 'deep'
            
            # ✅ CRITICAL FIX #1: Generate and display research plan BEFORE execution
            print("\n🔍 Analyzing query and generating research plan...")
            plan_result = orchestrator.generate_and_display_plan(query, research_depth)
            
            if plan_result['status'] in ['declined', 'unsupported_sector']:
                print(f"\n⚠️  {plan_result.get('message')}\n")
                continue
            
            # Display the research plan
            print("\n" + "="*80)
            print("📋 RESEARCH PLAN - PLEASE REVIEW")
            print("="*80)
            print(plan_result['plan'])
            print("="*80)
            
            # Get user approval
            while True:
                approval = input("\n✅ Proceed with this plan? (yes/no/modify) [yes]: ").strip().lower()
                
                if approval in ['', 'yes', 'y']:
                    print(f"\n🚀 Research plan approved! Starting {research_depth} research...")
                    print("="*80 + "\n")
                    break
                elif approval in ['no', 'n']:
                    print("\n❌ Research cancelled. You can enter a new query.\n")
                    break
                elif approval in ['modify', 'm']:
                    print("\n💡 Research plan modification:")
                    print("   You can adjust your query to change the research focus.")
                    print("   The plan will be regenerated with your new query.\n")
                    break
                else:
                    print("⚠️  Please enter 'yes', 'no', or 'modify'")
            
            if approval in ['no', 'n', 'modify', 'm']:
                continue
            
            # Execute research with approved plan
            results = orchestrator.execute_with_plan(query, research_depth, plan_result)
            
            # Display results
            if results.get('status') in ['declined', 'unsupported_sector']:
                print(f"\n⚠️  {results.get('message')}\n")
            elif results.get('status') == 'completed':
                print("\n" + "="*80)
                print("✅ RESEARCH COMPLETED SUCCESSFULLY")
                print("="*80)
                print(f"\n📄 Report saved to: {results.get('report_path')}")
                print(f"⏱️  Duration: {(results['completed_at'] - results['started_at']).total_seconds():.2f} seconds")
                print(f"🔬 Research steps: {len(results.get('research_steps', []))}")
                print(f"📚 Sources consulted: {len(results.get('web_search_results', []))}")
                
                # Display key findings
                if results.get('key_findings'):
                    print(f"\n💡 Key Findings:")
                    for i, finding in enumerate(results['key_findings'][:5], 1):
                        print(f"   {i}. {finding}")
                
                print("\n" + "="*80)
            else:
                print(f"\n❌ Research failed: {results.get('error', 'Unknown error')}\n")
                
        except KeyboardInterrupt:
            print("\n\n👋 Interrupted by user. Exiting...\n")
            break
        except Exception as e:
            logger.error(f"Error in interactive mode: {str(e)}")
            print(f"\n❌ Error: {str(e)}\n")


def run_single_query(query: str, research_depth: str = "deep", output_path: str = None, auto_approve: bool = False):
    """Run a single research query"""
    logger = get_logger()
    orchestrator = get_orchestrator()
    
    logger.info(f"Executing single query: {query}")
    logger.info(f"Research depth: {research_depth}")
    
    # ✅ CRITICAL FIX #1: Generate and display research plan
    print("\n🔍 Generating research plan...\n")
    plan_result = orchestrator.generate_and_display_plan(query, research_depth)
    
    if plan_result['status'] in ['declined', 'unsupported_sector']:
        print(f"\n{plan_result.get('message')}\n")
        return False
    
    # Display plan
    print("="*80)
    print("📋 RESEARCH PLAN")
    print("="*80)
    print(plan_result['plan'])
    print("="*80)
    
    # Get approval unless auto-approve is set
    if not auto_approve:
        approval = input("\n✅ Proceed? (yes/no) [yes]: ").strip().lower()
        if approval in ['no', 'n']:
            print("\n❌ Research cancelled.\n")
            return False
    
    print("\n🚀 Starting research...\n")
    
    # Execute research
    results = orchestrator.execute_with_plan(query, research_depth, plan_result)
    
    # Display results
    if results.get('status') in ['declined', 'unsupported_sector']:
        print(f"\n{results.get('message')}\n")
        return False
    elif results.get('status') == 'completed':
        print("\n" + "="*80)
        print("RESEARCH COMPLETED")
        print("="*80)
        print(f"Report: {results.get('report_path')}")
        print(f"Duration: {(results['completed_at'] - results['started_at']).total_seconds():.2f}s")
        print("="*80 + "\n")
        return True
    else:
        print(f"\nResearch failed: {results.get('error', 'Unknown error')}\n")
        return False


def run_demo():
    """Run demonstration with sample queries"""
    logger = get_logger()
    
    print("\n" + "="*80)
    print("DEMO MODE - Running sample queries")
    print("="*80 + "\n")
    
    demo_queries = [
        {
            "query": "Analyze the current state of IT services companies in India",
            "depth": "standard"
        },
        {
            "query": "What are the emerging trends in pharmaceutical R&D spending?",
            "depth": "standard"
        }
    ]
    
    for i, demo in enumerate(demo_queries, 1):
        print(f"\n{'='*80}")
        print(f"Demo Query {i}: {demo['query']}")
        print('='*80 + "\n")
        
        run_single_query(demo['query'], demo['depth'], auto_approve=True)
        
        if i < len(demo_queries):
            input("\nPress Enter to continue to next demo query...")
    
    print("\n" + "="*80)
    print("DEMO COMPLETED")
    print("="*80 + "\n")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Financial Deep Research Agent - AI-Powered Financial Analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python src/main.py
  
  # Single query
  python src/main.py --query "Analyze Infosys financial performance"
  
  # With specific depth
  python src/main.py --query "Compare IT companies" --depth comprehensive
  
  # Run demo
  python src/main.py --demo
  
  # Validate environment
  python src/main.py --validate
        """
    )
    
    parser.add_argument(
        '--query', '-q',
        type=str,
        help='Research query to execute'
    )
    
    parser.add_argument(
        '--depth', '-d',
        type=str,
        choices=['quick', 'standard', 'deep', 'comprehensive'],
        default='deep',
        help='Research depth level (default: deep)'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='Output file path for report'
    )
    
    parser.add_argument(
        '--demo',
        action='store_true',
        help='Run demonstration with sample queries'
    )
    
    parser.add_argument(
        '--validate',
        action='store_true',
        help='Validate environment configuration only'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    args = parser.parse_args()
    
    # Print banner
    print_banner()
    
    # Setup logger
    logger = setup_logger()
    
    # Initialize settings
    try:
        initialize_settings()
        logger.success("Settings initialized")
    except Exception as e:
        logger.error(f"Failed to initialize settings: {str(e)}")
        logger.error("Please check your .env file and configuration")
        sys.exit(1)
    
    # Validate environment
    if not validate_environment():
        logger.error("Environment validation failed. Please fix the issues and try again.")
        sys.exit(1)
    
    if args.validate:
        logger.success("Environment validation completed successfully!")
        sys.exit(0)
    
    # Run demo mode
    if args.demo:
        run_demo()
        sys.exit(0)
    
    # Run single query
    if args.query:
        success = run_single_query(args.query, args.depth, args.output)
        sys.exit(0 if success else 1)
    
    # Run interactive mode (default)
    run_interactive_mode()


if __name__ == "__main__":
    main()
