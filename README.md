# Web Server Request Handling Simulator

An interactive discrete-event simulation dashboard built with Python, SimPy, Streamlit, Pandas, and Matplotlib. It models random incoming web requests, queueing delays, and multi-server performance, and compares how adding more servers affects waiting and response times.

## Features
- Generates random incoming web requests (Poisson arrivals / exponential interarrival times)
- Simulates request queueing and processing across multiple servers using `simpy`
- Interactive sidebar controls for arrival rate, average service time, simulation duration, random seed, and server counts
- Side-by-side comparison of two scenarios (queue length over time, average wait vs. response time)
- Scaling experiment comparing 1 to 8 servers
- Expandable sample request logs for both scenarios

## Run Locally (VS Code)
```bash
git clone [https://github.com/](https://github.com/)<your-username>/web-server-simulator.git
cd web-server-simulator
pip install -r requirements.txt
streamlit run app.py
