#!/usr/bin/env python3

"""
AI Failure Analyzer - Use AI to analyze test failures and provide insights
Works with ANY AI provider: OpenAI, Claude, Gemini, Local models, or Fallback
"""

import json
from typing import Dict, List
from ai_provider import AIProviderFactory, AIProvider


class AIAnalyzer:
    """ AI-powered test failure analyzer - works with ANY AI provider """
    def __init__(self, provider: AIProvider = None, api_key: str = None,
                 model: str = "gpt-4", provider_type: str = "openai"):
        if provider:
            self.provider = provider
        elif api_key:
            self.provider = AIProviderFactory.create_provider(provider_type, api_key=api_key, model=model)
        else:
            self.provider = AIProviderFactory.auto_detect_provider()
        print(f"using AI Provider: {self.provider.get_provider_name()}")

    def analyze_failures(self, test_results: Dict) -> Dict:
        failed_tests = [t for t in test_results['tests'] if t['status'] == 'FAIL']
        if not failed_tests:
            return {
                'summary': 'All tests passed! No failures to analyze',
                'categories': {},
                'insights': {},
                'recommendations': []
            }
        print(f"Analyzing {len(failed_tests)} failed tests with AI...")
        analysis = {
            'summary': '',
            'categories': {},
            'insights': [],
            'recommendations': [],
            'failure_details': []
        }
        categories = self._categorize_failures(failed_tests)
        analysis['categories'] = categories
        for category, tests in categories.items():
            if tests:
                insights = self._analyze_category(category, tests)
                analysis['insights'].extend(insights)
        analysis['summary'] = self._generate_summary(test_results, categories)
        analysis['recommendations'] = self._get_recommendations(categories, failed_tests)
        analysis['failure_details'] = self._analyze_individual_failures(failed_tests[:10])
        return analysis

    def _categorize_failures(self, failed_tests: List[Dict]) -> Dict[str, List[Dict]]:
        categories = {
            'Software Bug': [],
            'Infrastructure': [],
            'Test Automation': [],
            'Configuration': [],
            'Timeout': [],
            'Unknown': []
        }
        for test in failed_tests:
            error_msg = test.get('error_message', '').lower()
            if 'timeout' in error_msg:
                categories['Timeout'].append(test)
            elif 'connection' in error_msg or 'network' in error_msg:
                categories['Infrastructure'].append(test)
            elif 'assertion' in error_msg or 'expected' in error_msg:
                categories['Software Bug'].append(test)
            elif 'not_found' in error_msg or 'missing' in error_msg:
                categories['Configuration'].append(test)
            elif 'keyword' in error_msg or 'variable' in error_msg:
                categories['Test Automation'].append(test)
            else:
                categories['Unknown'].append(test)
        return {k: v for k, v in categories.items() if v}

    def _analyze_category(self, category: str, tests: List[Dict]) -> List[str]:
        failure_summary = f"category: {category}\n\n"
        failure_summary += f"Number of failures: {len(tests)}\n\n"
        failure_summary += "Failed tests:\n"
        for test in tests[:5]:
            failure_summary += f"- {test['name']}: {test['error_message'][:200]}\n"

        prompt = f"""Analyze these test failures and provide insights:
{failure_summary}"""

        try:
            insight = self.provider.generate(
                prompt=prompt,
                system_prompt="You are an expert QA engineer analyzing test failures.",
                temperature=0.3,
                max_tokens=500
            )
            return [f"**{category}**", insight]
        except Exception as e:
            print(f"AI analysis failed for {category}: {str(e)}")
            return [f"**{category}**", f"{len(tests)} failures detected"]

    def _generate_summary(self, test_results: Dict, categories: Dict) -> str:
        """Generate overall summary AI"""

        stats = test_results['statistics']

        summary_data = {
            'total_tests': stats['total'],
            'passed': stats['passed'],
            'failed': stats['failed'],
            'pass_rate': stats['pass_rate'],
            'categories': {k: len(v) for k, v in categories.items()}
        }

        prompt = f"""Generate a concise executive summary for this test run:

{json.dumps(summary_data, indent=2)}

Include:
- Overall test health
- Key concerns
- Priority areas to address

Keep it under 100 words."""

        try:
            summary = self.provider.generate(
                prompt=prompt,
                system_prompt="You are a QA lead writing an executive summary.",
                temperature=0.3,
                max_tokens=200
            )

            return summary

        except Exception as e:
            print(f"⚠️ AI summary generation failed: {str(e)}")
            return f"Test run completed with {stats['failed']} failures out of {stats['total']} tests ({stats['pass_rate']:.1f}% pass rate)."

    def _get_recommendations(self, categories: Dict, failed_tests: List[Dict]) -> List[str]:
        """Get AI-powered recommendations"""

        recommendations = []

        if 'Software Bug' in categories and len(categories['Software Bug']) > 0:
            recommendations.append("🪲 *High Priority*: Investigate software bugs - these indicate functional issues")

        if 'Timeout' in categories and len(categories['Timeout']) > 3:
            recommendations.append("⏱️ *Performance*: Multiple timeout failures suggest performance degradation")

        if 'Infrastructure' in categories and len(categories['Infrastructure']) > 0:
            recommendations.append("🏗️ *Infrastructure*: Check test environment stability and connectivity")

        if 'Test Automation' in categories and len(categories['Test Automation']) > 0:
            recommendations.append("🤖 *Test Maintenance*: Update test automation code and fix flaky tests")
        try:
            prompt = f"""Based on these failure categories, provide 2-3 actionable recommendations:
{json.dumps({k: len(v) for k, v in categories.items()}, indent=2)}
Be specific and prioritized."""
            ai_recs = self.provider.generate(
                prompt=prompt,
                system_prompt="You are a QA expert providing recommendations.",
                temperature=0.3,
                max_tokens=300
            )
            ai_recommendations = ai_recs.split('\n')
            recommendations.extend([r.strip() for r in ai_recommendations if r.strip()])
        except Exception as e:
            print(f"⚠️ AI recommendations failed: {str(e)}")
        return recommendations[:5]

    def _analyze_individual_failures(self, failed_tests: List[Dict]) -> List[Dict]:
        """Analyze individual failures with AI"""

        failure_details = []

        for test in failed_tests:
            try:
                prompt = f"""Analyze this test failure and suggest a fix:

Test: {test['name']}
Suite: {test['suite']}
Error: {test['error_message']}

Provide:
1. Likely root cause (1 sentence)
2. Suggested fix (1-2 sentences)

Be concise."""

                analysis = self.provider.generate(
                    prompt=prompt,
                    system_prompt="You are a QA engineer debugging test failures.",
                    temperature=0.3,
                    max_tokens=200
                )

                failure_details.append({
                    "test_name": test['name'],
                    "error_message": test['error_message'],
                    "ai_analysis": analysis
                })

            except Exception as e:
                print(f"⚠️ AI analysis failed for {test['name']}: {str(e)}")
                failure_details.append({
                    "test_name": test['name'],
                    "error_message": test['error_message'],
                    "ai_analysis": "Analysis unavailable"
                })

        return failure_details


AIFailureAnalyzer = AIAnalyzer


if __name__ == "__main__":
    import sys
    import os

    if len(sys.argv) < 2:
        print("Usage: python ai_analyzer.py <test_results.json>")
        sys.exit(1)

    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("Error: Set OPENAI_API_KEY environment variable")
        sys.exit(1)

    with open(sys.argv[1], 'r') as f:
        test_results = json.load(f)

    analyzer = AIAnalyzer(api_key=api_key)
    analysis = analyzer.analyze_failures(test_results)

    print("\n" + "=" * 60)
    print("AI ANALYSIS:")
    print("=" * 60)
    print(f"\nSummary:\n{analysis['summary']}")
    print(f"\nCategories:")
    for category, tests in analysis['categories'].items():
        print(f"  {category}: {len(tests)} failures")
    print("\nRecommendations:")
    for rec in analysis['recommendations']:
        print(f"  {rec}")
