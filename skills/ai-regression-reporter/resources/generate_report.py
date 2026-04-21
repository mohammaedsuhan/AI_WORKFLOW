import os
import sys
import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
from framework_adapter import FrameworkAdapterFactory
from ai_analyzer import AIFailureAnalyzer
from ai_provider import AIProviderFactory
from html_generator import HTMLReportGenerator
from email_sender import EmailSender

class AIRegressionReporter(object):
    def __init__(self, config: Dict):
        self.config = config
        provider_type = config.get('ai_provider', 'openai')
        api_key = config.get('ai_api_key')
        model = config.get('ai_model', 'gpt-4')
        if api_key:
            provider = AIProviderFactory.create_provider(provider_type, api_key=api_key, model=model)
        else:
            provider = AIProviderFactory.auto_detect_provider()
        self.ai_analyzer = AIFailureAnalyzer(provider=provider)
        self.html_generator = HTMLReportGenerator()

    def generate_report(self, result_file: str, output_dir: str, framework_type: str = None) -> str:
        print("starting a AI Regression report generation...")
        print("Parsing test results...")
        if framework_type:
            print(f"using framework type: {framework_type}")
            adapter = FrameworkAdapterFactory.create_adapter(framework_type)
        else:
            print("auto-detecting framework type...")
            adapter = FrameworkAdapterFactory.auto_detect_framework(result_file)
            print(f" Detected framework type: {adapter.get_framework_name()}")
        test_results = adapter.parse_results(result_file)
        test_results = adapter.standardize_results(test_results)
        print("\n Running AI failure analysis...")
        ai_analysis = self.ai_analyzer.analyze_failures(test_results)
        print("\n Generating HTML report...")
        report_path = self.html_generator.generate_report(
            test_results=test_results,
            ai_analysis=ai_analysis,
            output_dir=output_dir,
            config=self.config
        )
        if self.config.get('send_email', False):
            print("Sending email...")
            self._send_email_report(report_path, test_results, ai_analysis)
        print(f"\n Report generated successfully: {report_path}")
        return report_path

    def _send_email_report(self, report_path: str, test_results: Dict, ai_analysis: Dict):
        email_sender = EmailSender(self.config)
        subject = self._generate_email_subject(test_results)
        body = self.generate_email_body(test_results, ai_analysis)
        email_sender.send_email(
            subject=subject,
            body=body,
            html_file=report_path,
            recipients=self.config.get('email_recipients', [])
        )

    def _generate_email_subject(self, test_results: Dict) -> str:
        stats = test_results.get('statistics', {})
        total = stats.get('total', 0)
        passed = stats.get('passed', 0)
        failed = stats.get('failed', 0)
        status = " PASSED" if failed == 0 else f" FAILED ({failed} failures)"
        return f"Regression report - {status} - {passed}/{total} tests passed"

    def generate_email_body(self, test_results: Dict, ai_analysis: Dict) -> str:
        """Generate email body with AI insights"""
        stats = test_results.get('statistics', {})
        body = f"""
        <h2>Test Execution Summary</h2>
        <ul>
            <li><strong>Total Tests:</strong> {stats.get('total', 0)}</li>
            <li><strong>Passed:</strong> {stats.get('passed', 0)}</li>
            <li><strong>Failed:</strong> {stats.get('failed', 0)}</li>
            <li><strong>Pass Rate:</strong> {stats.get('pass_rate', 0):.1f}%</li>
        </ul>
        <h2>AI Analysis Summary</h2>
        <p>{ai_analysis.get('summary', 'No AI analysis available')}</p>
        <h3>Failure Categories:</h3>
        <ul>
        """
        for category, count in ai_analysis.get('categories', {}).items():
            body += f"<li><strong>{category}:</strong> {count} failures</li>"
        body += """
        </ul>
        <p><em>See attached HTML report for detailed analysis.</em></p>
        """
        return body

def load_config(args) -> Dict:
    config = {}
    env_file = Path('.env')
    if env_file.exists():
        from dotenv import load_dotenv
        load_dotenv()
    config['ai_provider'] = args.ai_provider or os.getenv('AI_PROVIDER', 'openai')
    config['ai_api_key'] = (args.ai_api_key or
                            os.getenv('OPENAI_API_KEY') or
                            os.getenv('ANTROPIC_API_KEY') or
                            os.getenv('GOOGLE_API_KEY') or
                            os.getenv('AZURE_OPENAI_API_KEY'))
    config['ai_model'] = args.ai_model or os.getenv('AI_MODEL', 'gpt-4')
    config['send_email'] = args.send_email
    config['smtp_server'] = args.smtp_server or os.getenv('SMTP_SERVER')
    config['smtp_port'] = args.smtp_port or int(os.getenv('SMTP_PORT', 587))
    config['sender_email'] = args.sender_email or os.getenv('SENDER_EMAIL')
    config['email_password'] = args.email_password or os.getenv('EMAIL_PASSWORD')
    recipients_raw = args.email_recipients or os.getenv('EMAIL_RECIPIENTS', '')
    config['email_recipients'] = [r.strip() for r in recipients_raw.split(',') if r.strip()]
    config['report_title'] = args.report_tittle or os.getenv('REPORT_TITLE', 'Regression Test Report')
    config['project_name'] = args.project_name or os.getenv('PROJECT_NAME', 'Sierra SQA')  ## line to be change
    return config

def main():
    parser = argparse.ArgumentParser(
        description="Universal AI Regression Reporter - Works with ANY test framework",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
# Auto-detect framework
python generate_report.py --result-file output.xml --output-dir reports/

# specify framework explicitly
python generate_report.py --result-file.json --framework-type --output-dir reports/

#with AI analysis
python generate_report.py --result-file output.xml --output-dir reports/ --openai-api-key sk-xxx

#with email notification
python generate_report.py --result-file output.xml --output-dir reports/ --send-email --email-recipients team@example.com

Supported frameworks:
 - Robot Framework (output.xml)
 - pytest (JSON report)
 - JUnit (XML report)
 - TestNG (XML report)
 - Test (JSON report)
 - Mocha (JUnit XML)
        """
    )
    parser.add_argument('--result-file', required=True, help='Path to the result file(any framework)')
    parser.add_argument('--output-dir', default='reports', help='Output directory for reports')
    parser.add_argument('--framework', choices=['robot', 'pytest', 'junit', 'testng', 'jest', 'mocha', 'auto'],
                        default='auto', help='Test framework type (default: auto-detect)')

    parser.add_argument('--ai-provider', choices=['openai', 'chatgpt', 'anthropic', 'claude', 'google', 'azure', 'ollama', 'local', 'fallback', 'auto'],
                        default='auto', help='AI provider (default: auto-detect)')
    parser.add_argument('--ai-api-key', help='API key for AI provider (auto-detects from env vars)')
    parser.add_argument('--ai-model', help='AI model to use (default: provider-specific)')
    parser.add_argument('--skip-ai-analysis', action='store_true', help='skip AI-powered failure analysis')

    parser.add_argument('--send-email', action='store_true', help='Send report via email')
    parser.add_argument('--smtp-server', help='SMTP server address')
    parser.add_argument('--smtp-port', type=int, help='SMTP port(default: 587)')
    parser.add_argument('--sender-email', help='Sender email address')
    parser.add_argument('--email-password', help='Email password')
    parser.add_argument('--email-recipients', help='Email recipients')
    parser.add_argument('--report-tittle', help='Report title')
    parser.add_argument('--project-name', help='Project name')
    args = parser.parse_args()
    if not os.path.exists(args.result_file):
        print(f"Error: Result file not found: {args.result_file}")
        sys.exit(1)
    config = load_config(args)

    if not args.skip_ai_analysis and not config.get('ai_api_key') and args.ai_provider not in ['fallback', 'auto']:
        print(" Warning: No AI API key provided. Using fallback analysis.")
        print(" Set API key env var or use --ai-api-key")
        config['ai_provider'] = 'fallback'
    config['skip_ai_analysis'] = args.skip_ai_analysis
    os.makedirs(args.output_dir, exist_ok=True)
    framework_type = None if args.framework == 'auto' else args.framework
    try:
        reporter = AIRegressionReporter(config)
        report_path = reporter.generate_report(args.result_file, args.output_dir, framework_type=framework_type)
        print(f"\n{'='*60}")
        print(f"SUCCESS! Report generated at:")
        print(f" {os.path.abspath(report_path)}")
        print(f"{'='*60}\n")
    except Exception as e:
        print(f"\n Error generating report: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
