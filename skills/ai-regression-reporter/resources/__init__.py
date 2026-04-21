"""
AI Regression Reporter - Universal test report generation with AI analysis
"""

_version_ = "1.0.0"
_author_ = "AI Test Automation Team"

from .generate_report import AIRegressionReporter
from .framework_adapter import FrameworkAdapterFactory
from .ai_provider import AIProviderFactory
from .ai_analyzer import AIFailureAnalyzer

_all_ = [
    'AIRegressionReporter',
    'FrameworkAdapterFactory',
    'AIProviderFactory',
    'AIFailureAnalyzer'
]