"""
Enhanced logging system for the Financial Deep Research Agent.
Provides structured logging with research step tracking and performance monitoring.
"""

import logging
import sys
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime
from loguru import logger as loguru_logger
import json

from src.config.settings import get_settings


class ResearchLogger:
    """Enhanced logger with research-specific functionality"""
    
    def __init__(self, name: str = "FinancialResearchAgent"):
        self.name = name
        self.settings = get_settings()
        self._setup_logger()
        self.research_steps: list = []
        self.performance_metrics: Dict[str, Any] = {}
        
    def _setup_logger(self):
        """Setup loguru logger with file and console handlers"""
        # Remove default handler
        loguru_logger.remove()
        
        # Console handler with color
        loguru_logger.add(
            sys.stderr,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
            level=self.settings.logging.log_level,
            colorize=True
        )
        
        # File handler
        log_path = Path(self.settings.logging.log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        loguru_logger.add(
            str(log_path),
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level=self.settings.logging.log_level,
            rotation="10 MB",
            retention="30 days",
            compression="zip"
        )
        
        self.logger = loguru_logger.bind(name=self.name)
    
    def info(self, message: str, **kwargs):
        """Log info message"""
        self.logger.info(message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message"""
        self.logger.warning(message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message"""
        self.logger.error(message, **kwargs)
    
    def debug(self, message: str, **kwargs):
        """Log debug message"""
        self.logger.debug(message, **kwargs)
    
    def success(self, message: str, **kwargs):
        """Log success message"""
        self.logger.success(message, **kwargs)
    
    def log_research_step(
        self,
        step_number: int,
        step_type: str,
        description: str,
        query: Optional[str] = None,
        results_count: Optional[int] = None,
        duration: Optional[float] = None
    ):
        """Log a research step with structured data"""
        if not self.settings.logging.enable_step_logging:
            return
        
        step_data = {
            "timestamp": datetime.now().isoformat(),
            "step_number": step_number,
            "step_type": step_type,
            "description": description,
            "query": query,
            "results_count": results_count,
            "duration_seconds": duration
        }
        
        self.research_steps.append(step_data)
        
        log_msg = f"[Step {step_number}] {step_type}: {description}"
        if query:
            log_msg += f" | Query: '{query}'"
        if results_count is not None:
            log_msg += f" | Results: {results_count}"
        if duration:
            log_msg += f" | Duration: {duration:.2f}s"
        
        self.logger.info(log_msg)
    
    def log_performance_metric(self, metric_name: str, value: Any):
        """Log performance metrics"""
        if not self.settings.logging.enable_performance_metrics:
            return
        
        self.performance_metrics[metric_name] = {
            "value": value,
            "timestamp": datetime.now().isoformat()
        }
        
        self.logger.debug(f"Performance Metric - {metric_name}: {value}")
    
    def get_research_summary(self) -> Dict[str, Any]:
        """Get summary of research steps and metrics"""
        return {
            "total_steps": len(self.research_steps),
            "steps": self.research_steps,
            "performance_metrics": self.performance_metrics,
            "generated_at": datetime.now().isoformat()
        }
    
    def save_research_history(self, query: str, output_path: Optional[Path] = None):
        """Save research history to file"""
        if not self.settings.logging.save_research_history:
            return
        
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_query = "".join(c for c in query[:50] if c.isalnum() or c in (' ', '-', '_')).strip()
            filename = f"research_history_{safe_query}_{timestamp}.json"
            output_path = Path("./logs/research_history") / filename
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        history = {
            "query": query,
            "summary": self.get_research_summary()
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Research history saved to: {output_path}")
    
    def reset_research_tracking(self):
        """Reset research steps and metrics for new query"""
        self.research_steps = []
        self.performance_metrics = {}


class ProgressTracker:
    """Track and display progress for long-running research tasks"""
    
    def __init__(self, total_steps: int, description: str = "Research Progress"):
        from tqdm import tqdm
        self.pbar = tqdm(total=total_steps, desc=description, unit="step")
        self.current_step = 0
    
    def update(self, n: int = 1, description: Optional[str] = None):
        """Update progress"""
        if description:
            self.pbar.set_description(description)
        self.pbar.update(n)
        self.current_step += n
    
    def close(self):
        """Close progress bar"""
        self.pbar.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


# Global logger instance
_global_logger: Optional[ResearchLogger] = None


def get_logger(name: str = "FinancialResearchAgent") -> ResearchLogger:
    """Get or create global logger instance"""
    global _global_logger
    if _global_logger is None:
        _global_logger = ResearchLogger(name)
    return _global_logger


def setup_logger(name: str = "FinancialResearchAgent") -> ResearchLogger:
    """Setup and return logger instance"""
    return ResearchLogger(name)


# Backwards compatibility
def log_info(message: str):
    """Log info message (backwards compatible)"""
    get_logger().info(message)


def log_warning(message: str):
    """Log warning message (backwards compatible)"""
    get_logger().warning(message)


def log_error(message: str):
    """Log error message (backwards compatible)"""
    get_logger().error(message)


def log_debug(message: str):
    """Log debug message (backwards compatible)"""
    get_logger().debug(message)