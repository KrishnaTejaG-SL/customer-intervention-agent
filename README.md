# Customer Intervention Agent

## Overview
This project is an automated customer intervention agent designed to proactively manage customer success actions based on churn risk and usage metrics. It supports uploading customer data, analyzing churn risk, recommending interventions, and automating communication (email/WhatsApp) with customers.

## Features
- **Data Processing**: Load, validate, clean, and transform customer data
- **Advanced Analytics**: Enhanced churn risk scoring, customer segmentation, and lifetime value calculation
- **Intervention Engine**: Automated intervention recommendations based on multiple factors
- **Multi-channel Communication**: Email and WhatsApp notifications with customizable templates
- **Interactive Dashboard**: Streamlit web interface for data visualization and intervention management
- **Modular Architecture**: Clean, extensible code structure for easy customization

## Folder Structure

```
customer_intervention_agent/
├── data/
│   ├── sample_customers.csv      # Sample customer data
│   └── processed/                # Cleaned and processed data
├── logic/
│   ├── __init__.py               # Package initialization
│   ├── data_loader.py            # Data loading and validation
│   ├── data_cleaning.py          # Data cleaning and transformation
│   ├── analysis.py               # Core analysis functions
│   └── notifications.py          # Email/WhatsApp notification logic
├── scripts/
│   ├── run_app.py                # Main workflow orchestration
│   └── quick_analysis.py         # Quick analysis and ad-hoc tasks
├── tests/
│   └── test_notifications.py     # Testing functions
├── outputs/
│   ├── figures/                  # Generated visualizations
│   └── tables/                   # Output tables and reports
├── .env                          # Environment variables (API keys)
├── .gitignore                    # Git ignore patterns
├── requirements.txt              # Python dependencies
├── README.md                     # Project documentation
├── app.py                        # Streamlit web application
└── simple.py                     # WhatsApp test script
```

## How to Run

### 1. Setup Environment
```bash
# Clone repository
git clone <repository-url>
cd customer_intervention_agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\Activate.ps1
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Create a `.env` file in the project root:
```env
# Email Configuration
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password

# Twilio Configuration
TWILIO_ACCOUNT_SID=your_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_WHATSAPP_FROM=whatsapp:+14155238886
WHATSAPP_TO=whatsapp:+your_phone_number
```

### 3. Run the Application

#### Option A: Streamlit Web Interface
```bash
streamlit run app.py
```
Open your browser to `http://localhost:8501`

#### Option B: Command Line Workflow
```bash
# Run complete workflow
python scripts/run_app.py

# Quick analysis
python scripts/quick_analysis.py

# Analyze specific customer
python scripts/quick_analysis.py --customer "John Doe"

# Compare customer segments
python scripts/quick_analysis.py --segments
```

#### Option C: Test Notifications
```bash
# Test email and WhatsApp functionality
python tests/test_notifications.py

# Debug WhatsApp configuration
python scripts/whatsapp_debug.py
```

## Sample Customer CSV Fields

| Field Name        | Description                                                  |
|-------------------|--------------------------------------------------------------|
| id                | Unique customer identifier                                    |
| name              | Customer full name                                           |
| email             | Customer email address                                      |
| company           | Customer company name                                       |
| plan              | Subscription or service plan (e.g., Basic, Pro, Enterprise) |
| mrr               | Monthly recurring revenue                                   |
| signup_date       | Date when the customer signed up                            |
| last_login        | Last date/time customer logged in                           |
| health_score      | Customer health score (0-100)                               |
| churn_risk        | Predicted churn risk (0-1)                                  |
| nps_score         | Net Promoter Score from surveys (0-10)                      |
| support_tickets   | Number of support tickets raised                            |
| featureA_usage    | Usage count of Feature A                                    |
| featureB_usage    | Usage count of Feature B                                    |
| featureC_usage    | Usage count of Feature C                                    |
| is_active         | Boolean flag if customer is currently active (True/False)   |

## Core Functionality

### Data Processing Pipeline
1. **Data Loading**: Support for CSV and JSON formats with validation
2. **Data Cleaning**: Handle missing values, duplicates, and data type conversion
3. **Feature Engineering**: Create derived features like tenure, usage intensity, and risk categories
4. **Data Validation**: Ensure data quality and completeness

### Analysis Engine
1. **Enhanced Churn Risk**: Multi-factor risk scoring based on login activity, usage patterns, support tickets, and NPS
2. **Customer Segmentation**: Automatic categorization into High-Value, At-Risk, Power User, New Customer, and Inactive segments
3. **Intervention Recommendations**: AI-driven suggestions for customer success actions
4. **Priority Scoring**: Risk-based prioritization for intervention execution

### Communication System
1. **Email Notifications**: Professional email templates for different intervention types
2. **WhatsApp Integration**: Twilio-powered messaging for immediate customer engagement
3. **Template Management**: Customizable message content based on intervention type and urgency
4. **Bulk Operations**: Automated mass communication for multiple customers

## Output Files

The system generates several output files in the `outputs/` directory:
- `processed_customers.csv`: Cleaned and analyzed customer data
- `tables/customer_summary.csv`: Aggregated metrics and insights
- `tables/intervention_candidates.csv`: Customers requiring interventions

## Customization

### Adding New Analysis Functions
Extend `logic/analysis.py` with new functions and import them in `scripts/run_app.py`

### Customizing Notifications
Modify `logic/notifications.py` to add new communication channels or message templates

### Data Source Integration
Extend `logic/data_loader.py` to support additional data formats or APIs

## Testing

Run the test suite to verify functionality:
```bash
# Test notifications
python tests/test_notifications.py

# Run quick analysis
python scripts/quick_analysis.py --segments
```

## Future Improvements

- **Machine Learning**: Advanced ML models for churn prediction and intervention optimization
- **API Integration**: Connect with CRM systems and customer databases
- **Real-time Monitoring**: Live dashboard updates and alerting
- **A/B Testing**: Test different intervention strategies and measure effectiveness
- **Advanced Analytics**: Cohort analysis, customer journey mapping, and predictive modeling

## Troubleshooting

### Common Issues
1. **Import Errors**: Ensure virtual environment is activated and dependencies are installed
2. **Environment Variables**: Check `.env` file configuration and API credentials
3. **Data Format**: Verify CSV structure matches expected schema
4. **WhatsApp Issues**: Ensure Twilio sandbox is joined and phone numbers are properly formatted

### Getting Help
- Check the logs for detailed error messages
- Verify all required packages are installed: `pip list`
- Test individual components using the test scripts
- Ensure environment variables are properly set

---

For any questions or collaboration, feel free to reach out!
