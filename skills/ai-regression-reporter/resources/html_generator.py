# HTML Report Generator - Generate beautiful HTML reports with charts

import os
import json
from datetime import datetime
from typing import Dict, List


class HTMLReportGenerator:
    def generate_report(self, test_results: Dict, ai_analysis: Dict, output_dir: str, config: Dict) -> str:
        os.makedirs(output_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        report_path = os.path.join(output_dir, f"regression_report_{timestamp}.html")
        html_content = self._generate_html(test_results=test_results, ai_analysis=ai_analysis, config=config)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"HTML report saved: {report_path}")
        return report_path

    def _generate_html(self, test_results: Dict, ai_analysis: Dict, config: Dict) -> str:
        """Generate HTML content"""

        stats = test_results['statistics']

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{config.get('report_title', 'Regression Report')}</title>
    <style>
        {self._get_css()}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🤖 AI-Powered Regression Report</h1>
            <p class="subtitle">{config.get('project_name', 'Test Project')}</p>
            <p class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </header>

        <div class="summary-cards">
            {self._generate_summary_cards(stats)}
        </div>

        <div class="ai-summary">
            <h2>🧠 AI Analysis Summary</h2>
            <div class="summary-box">
                <p>{ai_analysis.get('summary', 'No AI analysis available')}</p>
            </div>
        </div>

        <div class="categories">
            <h2>📊 Failure Categories</h2>
            {self._generate_category_chart(ai_analysis.get('categories', {}))}
        </div>

        <div class="recommendations">
            <h2>💡 AI Recommendations</h2>
            {self._generate_recommendations(ai_analysis.get('recommendations', []))}
        </div>

        <div class="insights">
            <h2>🔍 Detailed Insights</h2>
            {self._generate_insights(ai_analysis.get('insights', []))}
        </div>

        <div class="test-results">
            <h2>🧪 Test Results</h2>
            {self._generate_test_table(test_results['tests'])}
        </div>

        <div class="failure-details">
            <h2>⚠️ AI Failure Analysis</h2>
            {self._generate_failure_details(ai_analysis.get('failure_details', []))}
        </div>
    </div>

    <script>
        {self._get_javascript()}
    </script>
</body>
</html>"""
        return html


    def _get_css(self) -> str:
        """Get CSS styles"""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            color: #333;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            padding: 40px;
        }

        header {
            text-align: center;
            margin-bottom: 40px;
            padding-bottom: 20px;
            border-bottom: 3px solid #667eea;
        }

        h1 {
            font-size: 2.5em;
            color: #667eea;
            margin-bottom: 10px;
        }

        .subtitle {
            font-size: 1.2em;
            color: #666;
            margin-bottom: 5px;
        }

        .timestamp {
            color: #999;
            font-size: 0.9em;
        }

        .summary-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }         
        .card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
            text-align: center;
            transition: transform 0.3s;
        }

        .card:hover {
            transform: translateY(-5px);
        }

        .card.success {
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        }

        .card.failure {
            background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%);
        }

        .card-value {
            font-size: 3em;
            font-weight: bold;
            margin-bottom: 10px;
        }

        .card-label {
            font-size: 1em;
            opacity: 0.9;
        }

        .ai-summary, .categories, .recommendations, .insights, .test-results, .failure-details {
            margin-bottom: 40px;
        }

        h2 {
            color: #667eea;
            margin-bottom: 20px;
            font-size: 1.8em;
            border-left: 5px solid #667eea;
            padding-left: 15px;
        }

        .summary-box {
            background: #f8f9fa;
            padding: 25px;
            border-radius: 10px;
            border-left: 5px solid #667eea;
            font-size: 1.1em;
            line-height: 1.6;
        }

        .category-item {
            background: #f8f9fa;
            padding: 15px 20px;
            margin-bottom: 10px;
            border-radius: 8px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .category-name {
            font-weight: 600;
            color: #333;
        }

        .category-count {
            background: #667eea;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
        }

        .recommendation-item {
            background: #fff3cd;
            border-left: 5px solid #ffc107;
            padding: 15px 20px;
            margin-bottom: 10px;
            border-radius: 8px;
        }

        .insight-item {
            background: #d1ecf1;
            border-left: 5px solid #17a2b8;
            padding: 15px 20px;
            margin-bottom: 15px;
            border-radius: 8px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }
        th{
            background: #667eea;
            color: white;
            padding: 15px;
            text-align: left;
            front-weight: 600;
        }
        
        td{
            padding: 12px 15px;
            border-bottom: 1px solid #eee;
        }
        
        tr:hover {
            background: #f8f9fa;
        }
        .status-pass {
            color: #28a745;
            font-weight: bold;
        }
        
        .status-fail {
            color: #dc3545;
            font-weight: bold;
        }
        
        .failure-details {
            background: #f8f9fa;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 10px;
            border-left: 5px solid #dc3545;
        }
        
        .failure-detail h3 {
            colour: #dc3545;
            margin-bottom: 10px;
        }
        
        .error-message {
            background: #fff;
            padding: 10px;
            border-radius: 5px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            margin: 10px 0;
            border: 1px solid #ddd;
        }
        .ai-analysis {
            background: #e73ff;
            padding: 15px;
            border-radius: 5px;
            margin-top: 10px;
            border-left: 3px solid #007bff;
        }
        """
    def _get_javascript(self):
        return """
        // Add interactivity
        document.querySelectorAll('.card').forEach(card => {
            card.addEventListener('click', function() {
                this.style.transform= 'scale(1.05)';
                setTimeout(() => {
                    this.style.transform= 'translateY(-5px)';
                    }, 200);
                });
            });
            //Filter test results
            function filterTests(status){
                const rows = document.querySelectorAll('.test-results tbody tr');
                rows.forEach(row => {
                    if(status === 'all' || row.dataset.status === status) {
                        row.style.display = '';
                    }else{
                        row.style.display = 'none';
                    }
                })
            }
            """

    def _generate_category_chart(self, categories: Dict) -> str:
        if not categories:
            return "<p>No categories available.</p>"
        html = ""
        for category, count in categories.items():
            html += f"""
            <div class=\"category-item\">
                <span class=\"category-name\">{category}</span>
                <span class=\"category-count\">{count}</span>
            </div>
            """
        return html
    def _generate_summary_cards(self, stats: Dict) -> str:
        return f"""
        <div class="card">
            <div class="card-value">{stats['total']}</div>
            <div class="card-label">Total Tests</div>
        </div>
        <div class="card success">
            <div class="card-value">{stats['passed']}</div>
            <div class="card-label">Passed</div>
        </div>
        <div class="card failure">
            <div class="card-value">{stats['failed']}</div>
            <div class="card-label">Failed</div>
        </div>
        <div class="card">
            <div class="card-value">{stats['pass_rate']:.1f}</div>
            <div class="card-label">Pass Rate</div>
        </div>
        """
    def _generate_recommendations(self, recommendations: List[str]) -> str:
        if not recommendations:
            return "<p>No recommendations available.</p>"
        html = ""
        for rec in recommendations:
            html += f'<div class="recommendation-item">{rec}</div>\n'
        return html
    def _generate_insights(self, insights: List[str]) -> str:
        if not insights:
            return "<p>No insights available.</p>"
        html = ""
        for insight in insights:
            html += f'<div class="insight-item">{insight}</div>\n'
        return html

    def _generate_test_table(self, tests: List[Dict]) -> str:
        html = """
        <table>
            <thead>
                <tr>
                    <th>Test Name</th>
                    <th>Suite</th>
                    <th>Status</th>
                    <th>Details</th>
                    <th>Messages</th>
                </tr>
            </thead>
            <tbody>
        """
        for test in tests:
            status_class = 'status-pass' if test['status'] == 'PASS' else 'status-fail'
            message = test.get('message') or ''
            suite = test.get('suite') or ''
            duration = float(test.get('duration') or 0)
            name = test.get('name') or ''
            html += f"""
            <tr data-status="{test['status'].lower()}">
                <td>{name}</td>
                <td>{suite}</td>
                <td class="{status_class}">{test['status']}</td>
                <td>{duration:.2f}s</td>
                <td>{message[:100]}{'...' if len(message) > 100 else ''}</td>
            </tr>
            """
        html += """
            </tbody>
        </table>
        """
        return html

    def _generate_failure_details(self, failure_details: List[Dict]) -> str:
        if not failure_details:
            return "<p>No failure details available.</p>"
        html = ""
        for detail in failure_details:
            html += f"""
            <div class="failure-details">
                <h3>{detail['test_name']}</h3>
                <div class="error-message">{detail['message']}</div>
                <div class="ai-analysis">
                    <strong>AI Analysis:</strong><br>
                    {detail['ai_analysis']}
                </div>
            </div>
            """
        return html
