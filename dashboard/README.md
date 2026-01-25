# 📊 AIpersona Interactive Dashboard

Professional Streamlit dashboard for exploring market simulation results, analyzing personas, and generating reports.

## Features

### 📈 Overview Tab
- **Key Metrics**: Adoption rate, confidence level, optimistic/pessimistic scenarios
- **Adoption Curve**: Interactive chart showing convergence across rounds with 95% confidence intervals
- **Round-by-Round Details**: Complete data table with all metrics per round

### 👥 Personas Tab
- **Summary Statistics**: Total personas, average age, gender distribution
- **City Tier Distribution**: Visual breakdown of tier_1, tier_2, tier_3
- **Persona Explorer**:
  - Filter by city tier, age range, income band
  - View detailed demographics, employment, income data
  - Expandable cards for each persona

### 🎯 Segments Tab
- **Top Segments**: Bar chart of highest-performing segments by adoption
- **Segment Analysis**: Detailed breakdown by tier + income combinations
- **Performance Metrics**: Adoption percentage and sample size per segment

### 📄 Reports Tab
- **PDF Generation**:
  - Executive summary (1-page, board-ready)
  - Detailed analysis (50-60 pages, comprehensive)
- **Raw Data Export**:
  - Market data (JSON)
  - Personas data (CSV)

## Installation

### Prerequisites
```bash
# Python 3.10+
python3 --version

# Install dependencies
pip3 install streamlit plotly pandas
```

### Verify Installation
```bash
# Test dashboard functionality
python3 test_dashboard.py

# Should show: "🎉 All tests passed! Dashboard is ready to run."
```

## Usage

### Quick Start
```bash
# Launch dashboard
streamlit run dashboard/app.py

# Dashboard opens in browser at http://localhost:8501
```

### Configuration

**Sidebar Controls:**
- **Select Market Simulation**: Choose from available results in `results/bayesian/`
- **Personas Directory**: Path to personas (default: `data/production_personas`)
- **Load Data Button**: Refresh data if files change

### Workflow

1. **Run Market Simulation** (if not done):
   ```bash
   python3 scripts/market_runner_v3.py \
       --product "AI Assistant" \
       --personas-dir data/production_personas \
       --count 100
   ```

2. **Launch Dashboard**:
   ```bash
   streamlit run dashboard/app.py
   ```

3. **Explore Results**:
   - Review adoption metrics in Overview tab
   - Filter personas by demographics in Personas tab
   - Analyze segment performance in Segments tab
   - Generate PDF reports in Reports tab

4. **Export Data**:
   - Download PDFs for presentations
   - Export raw JSON for further analysis
   - Export CSV for Excel/BI tools

## Dashboard Architecture

### Data Flow
```
Market Simulation JSON → Dashboard → Interactive Charts
                                   → Persona Filters
                                   → PDF Reports
                                   → Data Exports
```

### Key Components

**app.py** (400+ lines):
- Main dashboard application
- 4-tab interface
- Data loading with caching
- Interactive Plotly charts
- Integration with ReportGenerator

**Data Loading** (cached):
```python
@st.cache_data
def load_market_data(filepath):
    """Load and cache market simulation data"""

@st.cache_data
def load_personas(personas_dir, limit=None):
    """Load and cache personas"""
```

**Chart Types**:
- Line charts with confidence bands (adoption curves)
- Pie charts (tier/income distribution)
- Horizontal bar charts (segment performance)
- Data tables (round summaries, personas)

## Performance

### Optimization
- **Caching**: Market data and personas cached with `@st.cache_data`
- **Lazy Loading**: Only load displayed personas (configurable limit)
- **Efficient Filtering**: Client-side filtering for instant response

### Typical Performance
- **Load 1000 personas**: ~2-3 seconds (first load)
- **Subsequent loads**: <0.5 seconds (cached)
- **Chart rendering**: <1 second
- **PDF generation**: 5-10 seconds (executive), 20-30 seconds (detailed)

## Customization

### Modify Charts
Edit chart generation in `app.py`:
```python
# Example: Change color scheme
fig = px.bar(
    seg_df,
    x='Adoption',
    y='Segment',
    color='Adoption',
    color_continuous_scale='Viridis'  # Change this
)
```

### Add New Metrics
```python
# In Overview tab
col5 = st.columns(5)  # Add 5th column
with col5:
    st.metric(
        "New Metric",
        f"{new_value:.1f}%"
    )
```

### Custom Filters
```python
# In Personas tab
with col4:
    filter_occupation = st.multiselect(
        "Occupation",
        options=unique_occupations,
        default=[]
    )
```

## Troubleshooting

### No Market Files Found
**Error**: "No market simulation results found!"

**Solution**: Run a market simulation first:
```bash
python3 scripts/market_runner_v3.py --product "Test Product" --count 50
```

### Personas Directory Not Found
**Error**: "Error loading data: [Errno 2] No such file or directory"

**Solution**: Generate personas or update path:
```bash
# Generate personas
python3 scripts/persona_generator_prod.py --count 1000

# Or update path in dashboard sidebar
```

### PDF Generation Failed
**Error**: "Error: No module named 'reportlab'"

**Solution**: Install PDF dependencies:
```bash
pip3 install reportlab matplotlib seaborn
```

### Dashboard Won't Start
**Error**: "ModuleNotFoundError: No module named 'streamlit'"

**Solution**: Install Streamlit:
```bash
pip3 install streamlit plotly
```

### Charts Not Displaying
**Issue**: Blank charts or errors

**Solution**:
1. Check market data has `round_summaries`
2. Ensure at least 3+ personas per segment for segment analysis
3. Verify Plotly is installed: `pip3 install plotly`

## Production Deployment

### Local Network Access
```bash
# Allow network access
streamlit run dashboard/app.py \
    --server.address 0.0.0.0 \
    --server.port 8501
```

### Cloud Deployment (Streamlit Cloud)
1. Push repo to GitHub
2. Visit https://streamlit.io/cloud
3. Deploy from repository
4. Set secrets if needed

### Docker Deployment
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY . .

RUN pip3 install streamlit plotly pandas reportlab matplotlib seaborn

EXPOSE 8501

CMD ["streamlit", "run", "dashboard/app.py", \
     "--server.address", "0.0.0.0", \
     "--server.port", "8501"]
```

## Integration

### Embed in Existing Apps
```python
# Import dashboard components
from dashboard.app import load_market_data, load_personas

# Use in your app
market_data = load_market_data("results/bayesian/market.json")
personas = load_personas("data/production_personas", limit=100)
```

### API Access
For programmatic access, use the REST API (Task #4, pending):
```bash
# Start API server
python3 scripts/api_server.py

# Access via HTTP
curl http://localhost:8000/api/v1/market/{market_id}
```

## Value Proposition

### For Sales Demos
- **Visual Impact**: Interactive charts impress prospects
- **Real-Time Filtering**: Show customization capabilities
- **Professional PDFs**: Close deals with board-ready reports

### For Internal Analysis
- **Quick Insights**: Identify top segments instantly
- **Hypothesis Testing**: Filter personas to test assumptions
- **Data Export**: Feed into Excel/BI tools

### Pricing Impact
- **Without Dashboard**: ₹5-15L (just API/data)
- **With Dashboard**: ₹15-50L (visual + interactive)
- **With PDF Reports**: ₹50L-2Cr (executive-ready deliverables)

**10x multiplier**: Dashboard + reports = 10x higher perceived value

## Next Steps

### Completed ✅
- Interactive 4-tab dashboard
- Plotly charts with confidence bands
- Persona filtering by tier/age/income
- PDF generation integration
- Raw data export (JSON, CSV)

### Roadmap 🚧
- Real-time data sync (Task #3)
- REST API integration (Task #4)
- Custom branding/theming
- Multi-user authentication
- Scheduled report generation
- Email delivery

## Support

**Documentation**: See main README.md
**Issues**: Check logs in `logs/app.log`
**Testing**: Run `python3 test_dashboard.py`

---

**Built with ❤️ using Streamlit + Plotly + ReportLab**

*Part of AIpersona - Market Intelligence Platform*
