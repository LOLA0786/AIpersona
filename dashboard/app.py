"""
AIpersona Dashboard
Interactive dashboard for market simulation results

Run:
    streamlit run dashboard/app.py
"""

import streamlit as st
import json
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

# Add parent to path
sys.path.append(str(Path(__file__).parent.parent))

from src.reports import ReportGenerator


# Page config
st.set_page_config(
    page_title="AIpersona Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.big-font {
    font-size:30px !important;
    font-weight: bold;
}
.metric-card {
    background-color: #f0f2f6;
    padding: 20px;
    border-radius: 10px;
    box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_market_data(filepath):
    """Load market simulation data"""
    with open(filepath, 'r') as f:
        return json.load(f)


@st.cache_data
def load_personas(personas_dir, limit=None):
    """Load personas from directory"""
    personas = []
    persona_files = sorted(Path(personas_dir).glob("IN-PER-*.json"))

    if limit:
        persona_files = persona_files[:limit]

    for pfile in persona_files:
        with open(pfile, 'r') as f:
            personas.append(json.load(f))

    return personas


def main():
    # Header
    st.title("📊 AIpersona Market Intelligence Dashboard")
    st.markdown("---")

    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")

        # Market data selection
        market_files = list(Path("results/bayesian").glob("*.json")) if Path("results/bayesian").exists() else []

        if not market_files:
            st.error("No market simulation results found!")
            st.info("Run a market simulation first using:\n```\npython3 scripts/market_runner_v3.py\n```")
            return

        selected_market_file = st.selectbox(
            "Select Market Simulation",
            market_files,
            format_func=lambda x: x.name
        )

        # Personas directory
        personas_dir = st.text_input(
            "Personas Directory",
            value="data/production_personas"
        )

        # Load data
        if st.button("🔄 Load Data", type="primary"):
            st.cache_data.clear()
            st.experimental_rerun()

    # Load data
    try:
        market_data = load_market_data(selected_market_file)
        personas = load_personas(personas_dir, limit=1000)

        st.sidebar.success(f"✅ Loaded {len(personas)} personas")

    except Exception as e:
        st.error(f"Error loading data: {e}")
        return

    # Main content tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Overview",
        "👥 Personas",
        "🎯 Segments",
        "📄 Reports"
    ])

    # === TAB 1: OVERVIEW ===
    with tab1:
        st.header("Market Simulation Overview")

        # Product info
        st.subheader(f"Product: {market_data.get('product', 'N/A')}")

        # Key metrics
        is_bayesian = 'bayesian_prediction' in market_data

        if is_bayesian:
            pred = market_data['bayesian_prediction']
            adoption = pred['adoption_probability'] * 100
            confidence = pred.get('confidence_label', 'MEDIUM')
            ci_lower = pred['confidence_interval_95'][0] * 100
            ci_upper = pred['confidence_interval_95'][1] * 100

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric(
                    "Adoption Rate",
                    f"{adoption:.1f}%",
                    delta=f"±{(ci_upper-ci_lower)/2:.1f}%"
                )

            with col2:
                st.metric(
                    "Confidence",
                    confidence,
                    delta="95% CI"
                )

            with col3:
                st.metric(
                    "Optimistic",
                    f"{pred['scenarios']['optimistic']*100:.1f}%"
                )

            with col4:
                st.metric(
                    "Pessimistic",
                    f"{pred['scenarios']['pessimistic']*100:.1f}%"
                )

        else:
            adoption = market_data['final_prediction']['adoption_probability'] * 100
            trust = market_data['final_prediction']['trust_probability'] * 100

            col1, col2 = st.columns(2)
            with col1:
                st.metric("Adoption Rate", f"{adoption:.1f}%")
            with col2:
                st.metric("Trust Level", f"{trust:.1f}%")

        st.markdown("---")

        # Adoption curve
        st.subheader("📈 Adoption Convergence")

        round_summaries = market_data.get('round_summaries', [])
        rounds = [s['round'] for s in round_summaries]
        adoptions = [s['avg_adoption_prob'] * 100 for s in round_summaries]

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=rounds,
            y=adoptions,
            mode='lines+markers',
            name='Adoption',
            line=dict(color='#2E86DE', width=3),
            marker=dict(size=10)
        ))

        if is_bayesian and 'avg_uncertainty' in round_summaries[0]:
            uncertainties = [s.get('avg_uncertainty', 0) * 1.96 * 100 for s in round_summaries]
            upper = [a + u for a, u in zip(adoptions, uncertainties)]
            lower = [max(0, a - u) for a, u in zip(adoptions, uncertainties)]

            fig.add_trace(go.Scatter(
                x=rounds + rounds[::-1],
                y=upper + lower[::-1],
                fill='toself',
                fillcolor='rgba(46, 134, 222, 0.2)',
                line=dict(color='rgba(255,255,255,0)'),
                name='95% CI'
            ))

        fig.update_layout(
            xaxis_title="Round",
            yaxis_title="Adoption (%)",
            height=400,
            hovermode='x unified'
        )

        st.plotly_chart(fig, use_container_width=True)

        # Rounds table
        st.subheader("📋 Round-by-Round Details")
        rounds_df = pd.DataFrame(round_summaries)
        rounds_df['avg_adoption_prob'] = rounds_df['avg_adoption_prob'] * 100
        rounds_df['avg_trust_prob'] = rounds_df['avg_trust_prob'] * 100
        rounds_df = rounds_df.round(1)
        st.dataframe(rounds_df, use_container_width=True)

    # === TAB 2: PERSONAS ===
    with tab2:
        st.header("Persona Analysis")

        # Summary stats
        col1, col2, col3 = st.columns(3)

        with col1:
            tier_dist = {}
            for p in personas:
                tier = p.get('identity', {}).get('geo', {}).get('city_tier', 'unknown')
                tier_dist[tier] = tier_dist.get(tier, 0) + 1
            st.metric("Total Personas", len(personas))

        with col2:
            avg_age = sum(p.get('identity', {}).get('demographics', {}).get('age', 0) for p in personas) / len(personas)
            st.metric("Avg Age", f"{avg_age:.0f} years")

        with col3:
            male_count = sum(1 for p in personas if p.get('identity', {}).get('demographics', {}).get('gender') == 'male')
            st.metric("Gender Split", f"{male_count/len(personas)*100:.0f}% M")

        st.markdown("---")

        # Tier distribution
        st.subheader("📍 City Tier Distribution")

        tier_df = pd.DataFrame(list(tier_dist.items()), columns=['Tier', 'Count'])
        fig = px.pie(tier_df, values='Count', names='Tier', hole=0.4)
        st.plotly_chart(fig, use_container_width=True)

        # Persona explorer
        st.subheader("🔍 Persona Explorer")

        # Filters
        col1, col2, col3 = st.columns(3)

        with col1:
            filter_tier = st.multiselect(
                "City Tier",
                options=['tier_1', 'tier_2', 'tier_3'],
                default=[]
            )

        with col2:
            filter_age_range = st.slider(
                "Age Range",
                min_value=18,
                max_value=65,
                value=(18, 65)
            )

        with col3:
            filter_income = st.multiselect(
                "Income Band",
                options=['low', 'lower_mid', 'mid', 'upper_mid', 'high', 'ultra_high'],
                default=[]
            )

        # Apply filters
        filtered_personas = personas.copy()

        if filter_tier:
            filtered_personas = [p for p in filtered_personas
                               if p.get('identity', {}).get('geo', {}).get('city_tier') in filter_tier]

        filtered_personas = [p for p in filtered_personas
                           if filter_age_range[0] <= p.get('identity', {}).get('demographics', {}).get('age', 0) <= filter_age_range[1]]

        if filter_income:
            filtered_personas = [p for p in filtered_personas
                               if p.get('identity', {}).get('income', {}).get('income_band') in filter_income]

        st.info(f"Showing {len(filtered_personas)} personas")

        # Display personas
        if filtered_personas:
            for i, persona in enumerate(filtered_personas[:10], 1):
                with st.expander(f"{i}. {persona.get('persona_id', 'N/A')} - {persona.get('identity', {}).get('name', {}).get('full_name', 'N/A')}"):
                    col1, col2 = st.columns(2)

                    with col1:
                        st.write("**Demographics:**")
                        demo = persona.get('identity', {}).get('demographics', {})
                        st.write(f"- Age: {demo.get('age', 'N/A')}")
                        st.write(f"- Gender: {demo.get('gender', 'N/A')}")

                        geo = persona.get('identity', {}).get('geo', {})
                        st.write(f"- Location: {geo.get('city', 'N/A')}, {geo.get('state', 'N/A')}")
                        st.write(f"- Tier: {geo.get('city_tier', 'N/A')}")

                    with col2:
                        st.write("**Employment:**")
                        emp = persona.get('identity', {}).get('employment', {})
                        st.write(f"- Occupation: {emp.get('occupation', 'N/A')}")
                        st.write(f"- Industry: {emp.get('industry', 'N/A')}")

                        income = persona.get('identity', {}).get('income', {})
                        st.write(f"- Income: ₹{income.get('monthly_household_income_inr', 'N/A')}/month")
                        st.write(f"- Band: {income.get('income_band', 'N/A')}")

    # === TAB 3: SEGMENTS ===
    with tab3:
        st.header("Segment Performance")

        # Calculate segment adoption
        final_votes = [v for v in market_data.get("all_votes", [])
                      if v["round"] == market_data.get("rounds", 1)]

        segment_data = {}

        for vote in final_votes:
            persona_id = vote["persona_id"]
            persona = next((p for p in personas if p["persona_id"] == persona_id), None)

            if persona:
                tier = persona.get("identity", {}).get("geo", {}).get("city_tier", "unknown")
                income = persona.get("identity", {}).get("income", {}).get("income_band", "unknown")
                segment = f"{tier} - {income}"

                if segment not in segment_data:
                    segment_data[segment] = []

                segment_data[segment].append(vote["vote"]["adoption_prob"] * 100)

        # Calculate averages
        segment_avg = {seg: sum(vals)/len(vals) for seg, vals in segment_data.items() if len(vals) >= 3}
        segment_counts = {seg: len(vals) for seg, vals in segment_data.items()}

        # Sort by adoption
        sorted_segments = sorted(segment_avg.items(), key=lambda x: x[1], reverse=True)

        # Bar chart
        st.subheader("📊 Top Segments by Adoption")

        seg_df = pd.DataFrame([
            {'Segment': seg, 'Adoption': adopt, 'Count': segment_counts[seg]}
            for seg, adopt in sorted_segments[:10]
        ])

        fig = px.bar(
            seg_df,
            x='Adoption',
            y='Segment',
            orientation='h',
            text='Adoption',
            color='Adoption',
            color_continuous_scale='Viridis'
        )
        fig.update_traces(texttemplate='%{text:.1f}%', textposition='outside')
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)

        # Detailed table
        st.subheader("📋 Segment Details")
        st.dataframe(seg_df, use_container_width=True)

    # === TAB 4: REPORTS ===
    with tab4:
        st.header("Generate Reports")

        st.info("Generate PDF reports for presentations and documentation")

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📄 Executive Summary")
            st.write("1-page executive report with key findings")

            if st.button("Generate Executive PDF", key="exec"):
                with st.spinner("Generating executive report..."):
                    try:
                        generator = ReportGenerator(output_dir="reports")
                        output_path = generator.generate_executive_report(
                            market_data,
                            personas[:100],  # Use first 100 for speed
                            f"executive_{market_data.get('market_id', 'report')}.pdf"
                        )
                        st.success(f"✅ Generated: {output_path}")

                        with open(output_path, "rb") as f:
                            st.download_button(
                                "📥 Download Executive PDF",
                                f,
                                file_name=output_path.name,
                                mime="application/pdf"
                            )
                    except Exception as e:
                        st.error(f"Error: {e}")

        with col2:
            st.subheader("📊 Detailed Analysis")
            st.write("50-60 page detailed report with full analysis")

            if st.button("Generate Detailed PDF", key="detail"):
                with st.spinner("Generating detailed report (may take 30s)..."):
                    try:
                        generator = ReportGenerator(output_dir="reports")
                        output_path = generator.generate_detailed_report(
                            market_data,
                            personas[:100],
                            f"detailed_{market_data.get('market_id', 'report')}.pdf"
                        )
                        st.success(f"✅ Generated: {output_path}")

                        with open(output_path, "rb") as f:
                            st.download_button(
                                "📥 Download Detailed PDF",
                                f,
                                file_name=output_path.name,
                                mime="application/pdf"
                            )
                    except Exception as e:
                        st.error(f"Error: {e}")

        st.markdown("---")

        # Export raw data
        st.subheader("💾 Export Raw Data")

        col1, col2 = st.columns(2)

        with col1:
            # Market data JSON
            market_json = json.dumps(market_data, indent=2)
            st.download_button(
                "📥 Download Market Data (JSON)",
                market_json,
                file_name=f"market_{market_data.get('market_id', 'data')}.json",
                mime="application/json"
            )

        with col2:
            # Personas CSV
            personas_df = pd.DataFrame([
                {
                    'persona_id': p.get('persona_id'),
                    'name': p.get('identity', {}).get('name', {}).get('full_name'),
                    'age': p.get('identity', {}).get('demographics', {}).get('age'),
                    'gender': p.get('identity', {}).get('demographics', {}).get('gender'),
                    'city': p.get('identity', {}).get('geo', {}).get('city'),
                    'tier': p.get('identity', {}).get('geo', {}).get('city_tier'),
                    'occupation': p.get('identity', {}).get('employment', {}).get('occupation'),
                    'income': p.get('identity', {}).get('income', {}).get('monthly_household_income_inr'),
                    'income_band': p.get('identity', {}).get('income', {}).get('income_band'),
                }
                for p in personas
            ])

            st.download_button(
                "📥 Download Personas (CSV)",
                personas_df.to_csv(index=False),
                file_name="personas.csv",
                mime="text/csv"
            )

    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>Powered by <b>AIpersona</b> | Market Intelligence Platform</p>
        <p>Generated with Bayesian market simulation</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
