"""
Cybersecurity Threat Intelligence Dashboard
Professional Streamlit dashboard for RSS feed monitoring and threat analysis
"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from io import BytesIO
import logging

from database import SessionLocal, init_db
from models import RSSFeed, Article, CVEMention, Keyword
from analyzer import MetricsCalculator
from utils import setup_logging, calculate_time_ago, format_datetime
from config import DASHBOARD_TITLE, DASHBOARD_ICON, CHART_COLORS

# Page configuration
st.set_page_config(
    page_title="Cybersecurity Threat Intelligence",
    page_icon=DASHBOARD_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
    <style>
    /* Main dashboard styling */
    .main {
        background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 100%);
    }
    
    /* Metrics cards */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
        margin: 10px 0;
    }
    
    /* Headers */
    h1 {
        color: #00D9FF;
        text-shadow: 2px 2px 4px rgba(0,217,255,0.3);
    }
    
    h2, h3 {
        color: #FFD93D;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #1a1a2e;
    }
    
    /* Status badges */
    .status-active {
        background-color: #51CF66;
        padding: 4px 12px;
        border-radius: 12px;
        color: white;
        font-weight: bold;
    }
    
    .status-error {
        background-color: #FF5252;
        padding: 4px 12px;
        border-radius: 12px;
        color: white;
        font-weight: bold;
    }
    
    /* CVE badges */
    .cve-badge {
        background: linear-gradient(135deg, #FF6B6B 0%, #FF5252 100%);
        padding: 6px 12px;
        border-radius: 8px;
        color: white;
        font-weight: bold;
        margin: 4px;
        display: inline-block;
        box-shadow: 0 2px 4px rgba(255,82,82,0.4);
    }
    
    .cve-critical { background: linear-gradient(135deg, #FF0000 0%, #8B0000 100%); }
    .cve-high { background: linear-gradient(135deg, #FF5252 0%, #D32F2F 100%); }
    .cve-medium { background: linear-gradient(135deg, #FFD93D 0%, #FFA000 100%); }
    .cve-low { background: linear-gradient(135deg, #51CF66 0%, #2E7D32 100%); }
    </style>
""", unsafe_allow_html=True)

# Initialize logging
setup_logging(log_level='WARNING')  # Suppress debug logs in production

# Initialize database
@st.cache_resource
def get_database():
    """Initialize database connection"""
    init_db()
    return True

get_database()


def get_session():
    """Get database session"""
    return SessionLocal()


@st.cache_data(ttl=300)  # Cache for 5 minutes
def load_metrics(time_range_days):
    """Load all metrics data"""
    session = get_session()
    try:
        calculator = MetricsCalculator(session)
        
        # Get metrics
        velocity = calculator.calculate_threat_velocity(days=time_range_days)
        top_cves = calculator.get_top_cves(limit=20)
        top_keywords = calculator.get_top_keywords(limit=50)
        feed_reliability = calculator.get_feed_reliability()
        
        # Get total counts
        total_articles = session.query(Article).count()
        total_feeds = session.query(RSSFeed).count()
        total_cves = session.query(CVEMention).count()
        unique_cves = session.query(CVEMention.cve_id).distinct().count()
        
        return {
            'velocity': velocity,
            'top_cves': top_cves,
            'top_keywords': top_keywords,
            'feed_reliability': feed_reliability,
            'total_articles': total_articles,
            'total_feeds': total_feeds,
            'total_cves': total_cves,
            'unique_cves': unique_cves
        }
    finally:
        session.close()


def render_threat_velocity(velocity_data):
    """Render threat velocity chart"""
    st.subheader("📈 Threat Velocity - Article Ingestion Rate")
    
    if not velocity_data['dates']:
        st.info("No data available for the selected time range")
        return
    
    # Create plotly figure
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=velocity_data['dates'],
        y=velocity_data['counts'],
        mode='lines+markers',
        name='Articles',
        line=dict(color=CHART_COLORS['primary'], width=3),
        marker=dict(size=8, color=CHART_COLORS['secondary']),
        fill='tozeroy',
        fillcolor='rgba(0, 217, 255, 0.1)'
    ))
    
    # Add average line
    avg = velocity_data['average']
    fig.add_hline(
        y=avg,
        line_dash="dash",
        line_color=CHART_COLORS['warning'],
        annotation_text=f"Average: {avg:.1f}",
        annotation_position="right"
    )
    
    fig.update_layout(
        template='plotly_dark',
        height=400,
        xaxis_title="Date",
        yaxis_title="Number of Articles",
        hovermode='x unified',
        showlegend=True
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Display stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Articles", velocity_data['total'])
    with col2:
        st.metric("Daily Average", f"{avg:.1f}")
    with col3:
        max_count = max(velocity_data['counts']) if velocity_data['counts'] else 0
        st.metric("Peak Day", max_count)


def render_cve_heatmap(cve_data):
    """Render CVE frequency heatmap"""
    st.subheader("🔥 CVE Heatmap - Most Mentioned Vulnerabilities")
    
    if not cve_data:
        st.info("No CVEs detected yet")
        return
    
    # Prepare data
    df = pd.DataFrame(cve_data)
    
    # Create horizontal bar chart
    fig = go.Figure()
    
    # Color gradient based on frequency
    colors = px.colors.sequential.Reds_r
    
    fig.add_trace(go.Bar(
        y=df['cve_id'][::-1],  # Reverse for top-to-bottom display
        x=df['count'][::-1],
        orientation='h',
        marker=dict(
            color=df['count'][::-1],
            colorscale='Reds',
            showscale=True,
            colorbar=dict(title="Mentions")
        ),
        text=df['count'][::-1],
        textposition='outside'
    ))
    
    fig.update_layout(
        template='plotly_dark',
        height=600,
        xaxis_title="Number of Mentions",
        yaxis_title="CVE ID",
        showlegend=False,
        hovermode='y'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Display top CVEs with links
    st.markdown("**Quick Links to NVD:**")
    for cve in cve_data[:5]:
        cve_id = cve['cve_id']
        nvd_url = f"https://nvd.nist.gov/vuln/detail/{cve_id}"
        st.markdown(f"- [{cve_id}]({nvd_url}) - {cve['count']} mentions")


def render_keyword_cloud(keyword_data):
    """Render keyword cloud visualization"""
    st.subheader("☁️ Threat Keyword Cloud")
    
    if not keyword_data:
        st.info("No keywords extracted yet")
        return
    
    # Category filter
    categories = ['All'] + list(set([k['category'] for k in keyword_data]))
    selected_category = st.selectbox("Filter by Category", categories, key='keyword_filter')
    
    # Filter data
    if selected_category != 'All':
        filtered_keywords = [k for k in keyword_data if k['category'] == selected_category]
    else:
        filtered_keywords = keyword_data
    
    if not filtered_keywords:
        st.info(f"No keywords in category: {selected_category}")
        return
    
    # Prepare word frequency dictionary
    word_freq = {k['keyword']: k['frequency'] for k in filtered_keywords}
    
    # Generate word cloud
    wordcloud = WordCloud(
        width=1200,
        height=600,
        background_color='#1a1a2e',
        colormap='plasma',
        max_words=100,
        relative_scaling=0.5,
        min_font_size=10
    ).generate_from_frequencies(word_freq)
    
    # Display
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    plt.tight_layout(pad=0)
    
    st.pyplot(fig)
    
    # Display top keywords table
    st.markdown("**Top Keywords:**")
    df = pd.DataFrame(filtered_keywords[:20])
    df = df[['keyword', 'category', 'frequency']]
    df.columns = ['Keyword', 'Category', 'Frequency']
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_feed_reliability(feed_data):
    """Render source reliability metrics"""
    st.subheader("📡 RSS Feed Source Reliability")
    
    if not feed_data:
        st.info("No feeds configured yet")
        return
    
    # Prepare dataframe
    df = pd.DataFrame(feed_data)
    
    # Format columns
    df['reliability_score'] = df['reliability_score'].apply(lambda x: f"{x:.2%}")
    df['last_fetched'] = df['last_fetched'].apply(
        lambda x: calculate_time_ago(x) if x else 'Never'
    )
    
    # Status badges
    df['status'] = df['status'].apply(
        lambda x: '🟢 Active' if x == 'active' else '🔴 Error'
    )
    
    # Rename columns
    df_display = df[[
        'name', 'category', 'article_count', 'unique_cves', 
        'reliability_score', 'status', 'last_fetched'
    ]].copy()
    
    df_display.columns = [
        'Feed Name', 'Category', 'Articles', 'Unique CVEs',
        'Reliability', 'Status', 'Last Fetched'
    ]
    
    # Display table
    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Feed Name": st.column_config.TextColumn(width="medium"),
            "Reliability": st.column_config.TextColumn(width="small"),
        }
    )
    
    # Summary stats
    col1, col2, col3 = st.columns(3)
    with col1:
        active_feeds = len([f for f in feed_data if f['status'] == 'active'])
        st.metric("Active Feeds", active_feeds)
    with col2:
        total_articles = sum([f['article_count'] for f in feed_data])
        st.metric("Total Articles", total_articles)
    with col3:
        avg_reliability = sum([f['reliability_score'] for f in feed_data]) / len(feed_data) if feed_data else 0
        st.metric("Avg Reliability", f"{avg_reliability:.1%}")


def render_recent_articles():
    """Render recent articles sidebar"""
    st.sidebar.header("📰 Recent Articles")
    
    session = get_session()
    try:
        articles = session.query(Article).order_by(
            Article.fetch_date.desc()
        ).limit(10).all()
        
        if not articles:
            st.sidebar.info("No articles yet")
            return
        
        for article in articles:
            with st.sidebar.expander(f"📄 {article.title[:50]}..."):
                st.write(f"**Source:** {article.feed.name}")
                st.write(f"**Published:** {calculate_time_ago(article.published_date)}")
                
                # Show CVEs
                if article.cve_mentions:
                    cve_list = [cve.cve_id for cve in article.cve_mentions]
                    st.markdown(f"**CVEs:** {', '.join(cve_list)}")
                
                # Show summary
                st.write(article.summary[:200] + "..." if len(article.summary) > 200 else article.summary)
                
                # Link
                st.markdown(f"[Read Full Article]({article.url})")
    finally:
        session.close()


def main():
    """Main dashboard application"""
    
    # Header
    st.markdown(f"<h1 style='text-align: center;'>{DASHBOARD_ICON} {DASHBOARD_TITLE}</h1>", 
                unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: #888;'>Real-time Cybersecurity RSS Feed Monitoring & Threat Intelligence</p>", 
                unsafe_allow_html=True)
    
    # Sidebar controls
    st.sidebar.header("⚙️ Dashboard Controls")
    
    # Time range selector
    time_range_options = {
        "Last 24 Hours": 1,
        "Last 7 Days": 7,
        "Last 30 Days": 30,
        "Last 90 Days": 90,
        "All Time": 365
    }
    
    selected_range = st.sidebar.selectbox(
        "Time Range",
        list(time_range_options.keys()),
        index=1  # Default to 7 days
    )
    
    time_range_days = time_range_options[selected_range]
    
    # Refresh button
    if st.sidebar.button("🔄 Refresh Data", type="primary"):
        st.cache_data.clear()
        st.rerun()
    
    # Last update time
    st.sidebar.info(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Load metrics
    with st.spinner("Loading threat intelligence data..."):
        metrics = load_metrics(time_range_days)
    
    # Display overview metrics
    st.markdown("### 📊 Overview Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "📚 Total Articles",
            metrics['total_articles'],
            delta=None,
            help="Total number of articles ingested"
        )
    
    with col2:
        st.metric(
            "🔒 Unique CVEs",
            metrics['unique_cves'],
            delta=None,
            help="Distinct CVE IDs detected"
        )
    
    with col3:
        st.metric(
            "📡 Active Feeds",
            metrics['total_feeds'],
            delta=None,
            help="Number of RSS feed sources"
        )
    
    with col4:
        st.metric(
            "⚠️ Total CVE Mentions",
            metrics['total_cves'],
            delta=None,
            help="Total CVE mentions across all articles"
        )
    
    st.markdown("---")
    
    # Threat Velocity
    render_threat_velocity(metrics['velocity'])
    
    st.markdown("---")
    
    # Two columns for CVE and Keywords
    col1, col2 = st.columns(2)
    
    with col1:
        render_cve_heatmap(metrics['top_cves'])
    
    with col2:
        render_keyword_cloud(metrics['top_keywords'])
    
    st.markdown("---")
    
    # Feed Reliability
    render_feed_reliability(metrics['feed_reliability'])
    
    # Sidebar - Recent articles
    render_recent_articles()
    
    # Footer
    st.markdown("---")
    st.markdown(
        "<p style='text-align: center; color: #666;'>Built with ❤️ for Cybersecurity Professionals | "
        "Powered by Streamlit, feedparser, spaCy & SQLAlchemy</p>",
        unsafe_allow_html=True
    )


if __name__ == '__main__':
    main()
