import random
import simpy
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Web Server Simulator", layout="wide")
st.title("Web Server Request Handling Simulator")
st.write("Simulate random incoming web requests, queueing delays, and multi-server performance.")

# --- Core Simulation Function ---
def run_simulation(num_servers, arrival_rate, avg_service_time, sim_duration, seed=42):
    random.seed(seed)
    env = simpy.Environment()
    server = simpy.Resource(env, capacity=num_servers)
    records = []
    queue_log = []

    def handle_request(req_id):
        arrival_time = env.now
        with server.request() as req:
            queue_log.append((env.now, len(server.queue)))
            yield req
            start_time = env.now
            wait_time = start_time - arrival_time

            service_time = random.expovariate(1.0 / avg_service_time)
            yield env.timeout(service_time)

            finish_time = env.now
            response_time = finish_time - arrival_time
            records.append({
                "Request ID": req_id,
                "Arrival Time (s)": round(arrival_time, 3),
                "Start Time (s)": round(start_time, 3),
                "Finish Time (s)": round(finish_time, 3),
                "Waiting Time (s)": round(wait_time, 3),
                "Service Time (s)": round(service_time, 3),
                "Response Time (s)": round(response_time, 3),
            })

    def request_generator():
        req_id = 0
        while True:
            interarrival = random.expovariate(arrival_rate)
            yield env.timeout(interarrival)
            req_id += 1
            env.process(handle_request(req_id))

    env.process(request_generator())
    env.run(until=sim_duration)

    df = pd.DataFrame(records)
    q_df = pd.DataFrame(queue_log, columns=["Time (s)", "Queue Length"])

    total_service = df["Service Time (s)"].sum() if not df.empty else 0.0
    utilization = min((total_service / (num_servers * sim_duration)) * 100, 100.0) if sim_duration > 0 else 0.0

    summary = {
        "Servers": num_servers,
        "Requests Completed": len(df),
        "Avg Wait Time (s)": round(df["Waiting Time (s)"].mean(), 3) if not df.empty else 0.0,
        "Avg Response Time (s)": round(df["Response Time (s)"].mean(), 3) if not df.empty else 0.0,
        "Max Queue Length": int(q_df["Queue Length"].max()) if not q_df.empty else 0,
        "Server Utilization (%)": round(utilization, 1),
    }
    return df, q_df, summary

# --- Sidebar Controls ---
st.sidebar.header("Simulation Parameters")
arrival_rate = st.sidebar.slider("Incoming Request Rate (req/sec)", 1.0, 20.0, 6.0, 0.5)
avg_service_time = st.sidebar.slider("Avg Processing Time per Request (sec)", 0.1, 2.0, 0.4, 0.05)
sim_duration = st.sidebar.slider("Simulation Duration (sec)", 20, 300, 100, 10)
seed = st.sidebar.number_input("Random Seed", value=42, step=1)

st.sidebar.subheader("Scenario Comparison")
servers_a = st.sidebar.slider("Scenario A: Number of Servers", 1, 10, 2)
servers_b = st.sidebar.slider("Scenario B: Number of Servers", 1, 10, 4)

run_btn = st.sidebar.button("Run Simulation", type="primary")

if run_btn or "ran" not in st.session_state:
    st.session_state["ran"] = True

    df_a, q_a, sum_a = run_simulation(servers_a, arrival_rate, avg_service_time, sim_duration, seed)
    df_b, q_b, sum_b = run_simulation(servers_b, arrival_rate, avg_service_time, sim_duration, seed)

    # --- Key Metrics Comparison ---
    st.subheader("Scenario Comparison Summary")
    comp_df = pd.DataFrame([sum_a, sum_b], index=[f"Scenario A ({servers_a} servers)", f"Scenario B ({servers_b} servers)"])
    st.dataframe(comp_df, use_container_width=True)

    # --- Charts ---
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Queue Length Over Time**")
        fig1, ax1 = plt.subplots(figsize=(6, 3.5))
        ax1.plot(q_a["Time (s)"], q_a["Queue Length"], label=f"Scenario A ({servers_a} servers)", alpha=0.8)
        ax1.plot(q_b["Time (s)"], q_b["Queue Length"], label=f"Scenario B ({servers_b} servers)", alpha=0.8)
        ax1.set_xlabel("Time (s)")
        ax1.set_ylabel("Requests in Queue")
        ax1.legend()
        ax1.grid(True, linestyle="--", alpha=0.4)
        st.pyplot(fig1)

    with col2:
        st.markdown("**Average Wait vs. Response Time**")
        fig2, ax2 = plt.subplots(figsize=(6, 3.5))
        labels = ["Avg Wait Time (s)", "Avg Response Time (s)"]
        x = [0, 1]
        width = 0.35
        ax2.bar([i - width/2 for i in x], [sum_a["Avg Wait Time (s)"], sum_a["Avg Response Time (s)"]], width, label=f"A ({servers_a} servers)")
        ax2.bar([i + width/2 for i in x], [sum_b["Avg Wait Time (s)"], sum_b["Avg Response Time (s)"]], width, label=f"B ({servers_b} servers)")
        ax2.set_xticks(x)
        ax2.set_xticklabels(labels)
        ax2.set_ylabel("Seconds")
        ax2.legend()
        ax2.grid(True, axis="y", linestyle="--", alpha=0.4)
        st.pyplot(fig2)

    # --- Experiment: Scaling from 1 to 8 Servers ---
    st.subheader("Experiment: Effect of Adding More Servers")
    exp_results = []
    for s in range(1, 9):
        _, _, summary = run_simulation(s, arrival_rate, avg_service_time, sim_duration, seed)
        exp_results.append(summary)
    exp_df = pd.DataFrame(exp_results)

    fig3, ax3 = plt.subplots(figsize=(8, 3.2))
    ax3.plot(exp_df["Servers"], exp_df["Avg Wait Time (s)"], marker="o", label="Avg Wait Time (s)")
    ax3.plot(exp_df["Servers"], exp_df["Avg Response Time (s)"], marker="s", label="Avg Response Time (s)")
    ax3.set_xlabel("Number of Servers")
    ax3.set_ylabel("Time (seconds)")
    ax3.set_xticks(range(1, 9))
    ax3.legend()
    ax3.grid(True, linestyle="--", alpha=0.4)
    st.pyplot(fig3)

    # --- Sample Request Logs ---
    with st.expander("View Sample Request Logs (Scenario A & B)"):
        tab1, tab2 = st.tabs([f"Scenario A ({servers_a} servers)", f"Scenario B ({servers_b} servers)"])
        with tab1:
            st.dataframe(df_a.head(50), use_container_width=True)
        with tab2:
            st.dataframe(df_b.head(50), use_container_width=True)