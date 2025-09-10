import streamlit as st
import random
from graphviz import Digraph

st.set_page_config(page_title="Transaction Processing Simulator", layout="wide")

st.title("🌀 Transaction Processing Simulator with Visual Workflows")
st.write("Interactive demo of Traditional, Advanced, and Relaxed Transaction Models with SOA workflows.")

# Services to simulate
services = ["Bank", "Hotel", "Airline", "E-commerce"]

# Log function
def log(msg):
    st.session_state["logs"].append(msg)

# Visualize with Graphviz
def create_graph(edges, fail_node=None, compensation_edges=None):
    dot = Digraph()
    dot.attr("node", shape="box", style="rounded,filled", color="lightblue")

    for edge in edges:
        src, dst = edge
        dot.node(src)
        dot.node(dst)
        dot.edge(src, dst, color="black")

    if fail_node:
        dot.node(fail_node, style="filled", color="red")
    
    if compensation_edges:
        for edge in compensation_edges:
            src, dst = edge
            dot.edge(src, dst, style="dashed", color="orange", label="compensate")

    return dot

# Transaction Models Simulation
def two_phase_commit():
    log("🔹 Coordinator: Starting 2PC Protocol...")
    votes = []
    edges = []
    for service in services:
        decision = random.choice(["YES", "NO"])
        log(f"{service} votes: {decision}")
        edges.append(("Coordinator", service))
        votes.append(decision)
    if all(v == "YES" for v in votes):
        log("✅ All voted YES → COMMIT sent to all services.")
        return create_graph(edges)
    else:
        log("❌ Some voted NO → ROLLBACK sent to all services.")
        return create_graph(edges, fail_node="Coordinator")

def nested_transactions():
    log("🔹 Starting Nested Transaction...")
    edges = []
    for service in services:
        log(f"{service} sub-transaction begins...")
        edges.append(("Parent", service))
        if random.random() < 0.8:
            log(f"{service} sub-transaction COMMITTED.")
        else:
            log(f"{service} sub-transaction FAILED → Parent transaction ROLLBACK.")
            return create_graph(edges, fail_node=service)
    log("✅ All sub-transactions successful → Parent transaction COMMITTED.")
    return create_graph(edges)

def compensation_saga():
    log("🔹 Executing Saga (Compensating Transactions)...")
    executed = []
    edges = []
    comp_edges = []
    for service in services:
        log(f"{service} step executed.")
        executed.append(service)
        if len(executed) > 1:
            edges.append((executed[-2], executed[-1]))
        if random.random() < 0.2:
            log(f"⚠️ {service} FAILED → Compensating previous steps...")
            for s in reversed(executed[:-1]):
                log(f"↩️ Compensation: Undo {s}")
                comp_edges.append((service, s))
            return create_graph(edges, fail_node=service, compensation_edges=comp_edges)
    log("✅ Saga Completed Successfully.")
    return create_graph(edges)

def relaxed_model():
    log("🔹 Relaxed Model → Allowing partial commits...")
    edges = []
    for i, service in enumerate(services):
        if i > 0:
            edges.append((services[i-1], service))
        if random.random() < 0.5:
            log(f"{service} COMMITTED.")
        else:
            log(f"{service} SKIPPED (relaxed constraint).")
    log("⚠️ Final State: May not be fully consistent but system continues.")
    return create_graph(edges)

def transactional_workflow():
    log("🔹 Executing Workflow across services...")
    sequence = [("Bank", "Airline"), ("Airline", "Hotel"), ("Hotel", "E-commerce")]
    for step in sequence:
        src, dst = step
        log(f"Executing: {src} → {dst}")
        if random.random() < 0.2:
            log(f"❌ Failure at {src} → {dst}. Workflow aborted.")
            return create_graph(sequence, fail_node=dst)
    log("✅ Workflow completed successfully.")
    return create_graph(sequence)


# Sidebar controls
st.sidebar.header("⚙️ Choose Transaction Model")
model = st.sidebar.radio("Select a model:", [
    "Two-Phase Commit (2PC)",
    "Nested Transactions",
    "Compensation / Saga",
    "Relaxed Transaction Model",
    "Transactional Workflow"
])

if "logs" not in st.session_state:
    st.session_state["logs"] = []

if st.sidebar.button("▶️ Run Simulation"):
    st.session_state["logs"] = []  # reset logs
    graph = None
    if model == "Two-Phase Commit (2PC)":
        graph = two_phase_commit()
    elif model == "Nested Transactions":
        graph = nested_transactions()
    elif model == "Compensation / Saga":
        graph = compensation_saga()
    elif model == "Relaxed Transaction Model":
        graph = relaxed_model()
    elif model == "Transactional Workflow":
        graph = transactional_workflow()
    st.session_state["graph"] = graph

# Layout
col1, col2 = st.columns(2)

with col1:
    st.subheader("📜 Transaction Log")
    for entry in st.session_state["logs"]:
        st.write(entry)

with col2:
    st.subheader("📊 Workflow Visualization")
    if "graph" in st.session_state and st.session_state["graph"]:
        st.graphviz_chart(st.session_state["graph"])
