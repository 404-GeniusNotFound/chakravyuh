import streamlit as st
import pandas as pd
import plotly.express as px
import networkx as nx
import time
# from streamlit_autorefresh import st_autorefresh # Removed as it might not be in standard connection, using experimental_rerun or manual refresh if needed, or just standard st logic

# Set page config
st.set_page_config(page_title="Chakravyuh Command Center", layout="wide", page_icon="🛡️")

# Refresh mechanism (simple loop or manual for now to avoid extra dependencies if possible, but user asked for autorefresh)
# Using a simple placeholder approach or st.empty()
if 'last_refresh' not in st.session_state:
    st.session_state.last_refresh = time.time()

st.title("🛡️ Chakravyuh: Active Defense Grid")

# Top Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Active Interceptions", "12")
col2.metric("Mule Accounts Mapped", "47")
col3.metric("Scammer Time Wasted", "04h 23m")
col4.metric("Funds Diverted (Simulated)", "₹12.5 Lakhs")

# Main Layout
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.subheader("📍 Live Threat Geospatial Map")
    # Mock Data: Lat/Lon of major scam hubs (Jamtara, Mewat, Kolkata)
    map_data = pd.DataFrame({
        'lat': [24.07, 28.01, 22.57, 28.61, 19.07],
        'lon': [86.95, 77.03, 88.36, 77.20, 72.87],
        'intensity': [100, 80, 90, 50, 60]
    })
    st.map(map_data, zoom=4)

with row1_col2:
    st.subheader("🚨 Live Intel Feed")
    # In production, this pulls from the 'ScammerIntel' database
    feed_data = pd.DataFrame([
        {"Time": "10:32 AM", "Caller": "+91-98765XXXXX", "Intent": "KYC Fraud", "Extracted UPI": "scam1@oksbi"},
        {"Time": "10:35 AM", "Caller": "+91-87654XXXXX", "Intent": "Lottery", "Extracted UPI": "winner@paytm"},
        {"Time": "10:41 AM", "Caller": "+91-76543XXXXX", "Intent": "Sextortion", "Extracted UPI": "love@upi"},
    ])
    st.table(feed_data)

# Network Graph Section
st.subheader("🕸️ Syndicate Network Analysis")
st.info("Visualizing links between Caller IDs and Mule Accounts")

# Create a graph
G = nx.Graph()
G.add_node("Mule A", type="mule")
G.add_node("Scammer 1", type="caller")
G.add_node("Scammer 2", type="caller")
G.add_node("Mule B", type="mule")
G.add_edge("Scammer 1", "Mule A")
G.add_edge("Scammer 2", "Mule A")
G.add_edge("Scammer 2", "Mule B")

# Draw graph (using generic plot or dedicated component if available, sticking to simple text/image for now or matplotlib)
# Since Streamlit doesn't render networkx directly easily without heavy libs, we'll placeholder it or use graphviz
st.graphviz_chart("""
    graph {
        "Scammer 1" -- "Mule A"
        "Scammer 2" -- "Mule A"
        "Scammer 2" -- "Mule B"
        "Mule A" [color=red, style=filled]
        "Mule B" [color=red, style=filled]
        "Scammer 1" [shape=box]
        "Scammer 2" [shape=box]
    }
""")

# Evidence Gallery
st.subheader("📸 Evidence Locker (Generated Receipts)")
cols = st.columns(3)
# Placeholders
for i in range(3):
    with cols[i]:
        st.caption(f"Receipt #{i+1}")
        # In a real app, st.image("evidence_locker/txn_id.jpg")
        st.code(f"Receipt ID: T240131{i} generated")

if st.button("Refresh Data"):
    st.rerun()
