# AI Regression Reporter Skill

*Description:* Generate intelligent test reports from Robot Framework results with AI-powered failure analysis, categorization, and recommendations.

## Features

-   🗃️ *Automated Report Generation* - Parse Robot Framework output.xml files
-   🧠 *AI-Powered Analysis* - Use GPT-4 to analyze failures and provide insights
-   📊 *Interactive HTML Reports* - Beautiful, responsive reports with charts
-   ✉️ *Email Notifications* - Automatically send reports to stakeholders
-   🏷️ *Failure Categorization* - Intelligent categorization (Software Bug, Infrastructure, etc.)
-   💡 *Smart Recommendations* - AI-generated actionable recommendations

## Quick Start

### 1. Install Dependencies

```bash
pip install openai python-dotenv
```
### 2. Configure Environment

Create a `.env` file:

```bash
# AI Configuration
OPENAI_API_KEY=your_openai_api_key_here
AI_MODEL=gpt-4
```

```bash
# Email Configuration (optional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@example.com
EMAIL_PASSWORD=your_password
EMAIL_RECIPIENTS=team@example.com
```

### 3. Generate Report

```bash
python .windsurf/skills/ai-regression-reporter/resources/generate_report.py \
  --output-xml path/to/output.xml \
  --output-dir reports/
```
### Usage Examples
### Basic Report 
```bash
python generate_report.py \
  --output-xml output.xml \
  --output-dir reports/ \
  --skip-ai-analysis
```
### Report with AI Analysis
```bash
python generate_report.py \
  --output-xml output.xml \
  --output-dir reports/ \
  --open-ai-analysis
```

### With Email Notification
```bash
python generate_report.py \
  --output-xml output.xml \
  --output-dir reports/ \
  --send-email
  --openai-api-key sk-xxxxx
```

### With Email Notification and AI Analysis
```bash
python generate_report.py \
  --output-xml output.xml \
  --output-dir reports/ \
  --send-email \
  --email-recipients team@example.com manager@example.com
```


### Full Configuration

```bash
python generate_report.py \
  --output-xml output.xml \
  --output-dir reports/ \
  --openai-api-key sk-xxxxx \
  --ai-model gpt-4 \
  --send-email \
  --smtp-server smtp.gmail.com \
  --smtp-port 587 \
  --sender-email sender@example.com \
  --email-password your_password \
  --email-recipients team@example.com \
  --report-title "Sierra Regression Report" \
  --project-name "Sierra SQA"
  ```

## Command-Line Arguments

### Required
- --output-xml - Path to Robot Framework output.xml file

### Optional
- --output-dir - Output directory for reports (default: reports/)
- --openai-api-key - OpenAI API key for AI analysis
- --ai-model - AI model to use (default: gpt-4)
- --skip-ai-analysis - Skip AI-powered analysis
- --send-email - Send report via email
- --smtp-server - SMTP server address
- --smtp-port - SMTP port (default: 587)
- --sender-email - Sender email address
- --email-password - Email password
- --email-recipients - Space-separated list of recipients
- --report-title - Custom report title
- --project-name - Project name for report

## Output

The skill generates:

1. *HTML Report* - Interactive report with:
   - Summary cards (Total, Passed, Failed, Pass Rate)
   - AI-generated executive summary
   - Failure categorization chart
   - AI recommendations
   - Detailed test results table
   - Individual failure analysis with AI insights

2. *Email Notification* (if enabled) - Email with:
   - Test execution summary
   - AI analysis highlights
   - HTML report attachment

## AI Analysis Features

### Failure Categorization
- Software Bug
- Infrastructure
- Test Automation
- Configuration
- Timeout
- Unknown


### AI Insights
- Root cause analysis
- Common pattern detection
- Specific fix recommendations

### Recommendations
- Prioritized action items
- Performance optimization suggestions
- Test maintenance recommendations

## Integration with CI/CD

### Jenkins Example

```groovy
stage('Generate AI Report') {
    steps {
        sh '''
            python .windsurf/skills/ai-regression-reporter/resources/generate_report.py \
              --output-xml output.xml \
              --output-dir ${WORKSPACE}/reports \
              --send-email \
              --email-recipients ${EMAIL_RECIPIENTS}
        '''
        publishHTML([
            reportDir: 'reports',
            reportFiles: 'regression_report.html',
            reportName: 'AI Regression Report'
        ])
    }
}
```
### GitHub Actions Example

- name: Generate AI Report
  env:
    OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  run: |
    python .windsurf/skills/ai-regression-reporter/resources/generate_report.py \
      --output-xml output.xml \
      --output-dir reports/

- name: Upload Report
  uses: actions/upload-artifact@v3
  with:
    name: regression-report
    path: reports/

## Troubleshooting

### No AI Analysis
- Check OPENAI_API_KEY is set correctly
- Verify API key has sufficient credits
- Use --skip-ai-analysis to generate report without AI

### Email Not Sending
- Verify SMTP configuration
- Check firewall/network settings
- For Gmail, enable "Less secure app access" or use App Password

### Report Generation Fails
- Ensure output.xml is valid Robot Framework output
- Check file permissions
- Verify Python dependencies are installed

## Examples

See examples/ directory for:
- Sample output.xml files
- Generated HTML reports
- Configuration examples

## License

Internal use only.