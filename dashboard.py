import streamlit as st
import requests
import pandas as pd
import time
import socket

st.set_page_config(page_title="Server Health Monitor", layout="wide")
st.title("🖥️ System Health Command Center")

#api ural to fetch
API_URL = "http://127.0.0.1:8000"

#get the local hostname automatically
default_host = socket.gethostname()
server_id = st.sidebar.text_input("Target Server ID", value=default_host)
auto_refresh = st.sidebar.checkbox("Enable Auto-Refresh (2s)", value=True)

#data fetching function
def get_data(server):
    try:
        response = requests.get(f"{API_URL}/stats/{server}")
        if response.status_code == 200:
            return response.json()
        else:
            st.error("Server found, but returned error.")
            return []
    except:
        st.error("🚨 Backend API is offline!")
        return []

#use a container so we can refresh just this part
placeholder = st.empty()

#runs repeatedly
while True:
    with placeholder.container():
        data = get_data(server_id)
        
        if data:
            df = pd.DataFrame(data)
            
            # timestamp string to datetime objects for chart
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            #gets latest readings
            latest = df.iloc[-1]
            
            #displays fetchedd metrics
            kpi1, kpi2, kpi3 = st.columns(3)
            
            
            kpi1.metric(
                label="CPU Usage",
                value=f"{latest['cpu_usage']}%",
                delta=f"{latest['cpu_usage'] - df.iloc[-2]['cpu_usage']:.1f}%" if len(df) > 1 else None,
                #implemented to show red color for increase and green for decrease (good and bad indication)
                delta_color="inverse" 
            )
            
            
            kpi2.metric(
                label="RAM Usage",
                value=f"{latest['ram_usage']}%",
                delta_color="inverse"
            )
            
            # Timestamp
            kpi3.metric(
                label="Last Heartbeat",
                value=latest['timestamp'].strftime("%H:%M:%S")
            )

            #system implemented to alert high usage
            if latest['cpu_usage'] > 50: 
                st.error(f"⚠️ HIGH CPU LOAD DETECTED: {latest['cpu_usage']}%")

            st.subheader("CPU & RAM History (Last 100 ticks)")
            
            chart_data = df.set_index("timestamp")[['cpu_usage', 'ram_usage']]
            st.line_chart(chart_data)
            
        else:
            st.warning("Waiting for data... (Is the Agent running?)")

    if auto_refresh:
        time.sleep(2)
    else:
        break