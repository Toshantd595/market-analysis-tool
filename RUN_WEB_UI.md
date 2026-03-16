# Market Analysis Tool - Web UI

Production-quality web interface for comprehensive company market analysis with real data sources.

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Environment Variables
```bash
export ANTHROPIC_API_KEY='your-claude-api-key'
```

### 3. Run the Web Server
```bash
python app.py
```

The application will be available at: **http://localhost:5000**

## 📊 Features

- **Interactive Web UI**: Input company name and select competitors
- **Real Data Integration**: Fetches data from:
  - NewsAPI (real-time articles)
  - Wikipedia API (company information)
  - Web scraping (competitor website analysis)
  - Alpha Vantage (economic indicators)

- **Production Analysis**: Six types of analysis
  - Market Analysis
  - Competitor Benchmarking
  - SWOT Analysis
  - Feasibility Assessment
  - Financial Projections
  - Strategic Recommendations

- **Confidence Scoring**: All data points include 0-1 confidence scores
- **Source Attribution**: Complete audit trail of data sources
- **Multiple Report Formats**: JSON, HTML, and comprehensive analysis documents

## 🔧 Architecture

```
Flask Web Server (app.py)
    ↓
Input Form (HTML/CSS/JS)
    ↓
Data Pipeline:
    1. Fetcher (real APIs)
    2. Parser (structure data)
    3. Validator (quality scoring)
    4. Claude Analyzer (synthesis)
    5. Report Generator (multiple formats)
    ↓
Results & Downloads
```

## 📝 Configuration

Edit `config.json` to:
- Change default company (currently: Times of India)
- Update competitor list
- Configure API keys:
  - Claude API
  - NewsAPI
  - Alpha Vantage

## 🎯 API Endpoints

- **POST /api/analyze** - Start analysis
  ```json
  {
    "company": "Company Name",
    "competitors": ["Competitor 1", "Competitor 2"]
  }
  ```

- **GET /api/status/<analysis_id>** - Get progress

- **GET /api/report/<analysis_id>/<report_type>** - Download reports
  - Types: `json`, `html`, `comprehensive`

- **GET /api/config** - Get configuration

## 📊 Example Usage

1. Open http://localhost:5000
2. Enter company name (default: Times of India)
3. Add/remove competitors
4. Click "Run Production Analysis"
5. Monitor progress in real-time
6. View results and download reports

## ⚙️ Data Quality

- All analyses based on verified data sources
- Confidence scores (0.7-0.9) indicate data quality
- Error handling with graceful fallbacks
- Rate limiting respects API ToS

## 🐛 Troubleshooting

**SSL Certificate Errors**: Use certifi package (included)
**API Key Issues**: Ensure ANTHROPIC_API_KEY is set
**Port 5000 Already in Use**: Change port in app.py or kill process

## 📦 Production Deployment

For production deployment:
1. Use a production WSGI server (gunicorn, uWSGI)
2. Enable HTTPS
3. Set up proper error logging
4. Use environment variables for API keys
5. Configure CORS if needed

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 📚 Documentation

- `README.md` - Project overview
- `GETTING_STARTED.md` - Setup guide
- `config.json` - Configuration reference
- Code comments in source files

---

**Status**: Production Ready ✅
**Last Updated**: 2026-03-17
