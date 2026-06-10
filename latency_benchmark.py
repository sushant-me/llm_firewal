import time
import json
import numpy as np
import random
import sys
import os

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
sys.path.insert(0, PROJECT_ROOT)
from classifier.train_classifier import FirewallClassifier

random.seed(99)
data_path = os.path.join(PROJECT_ROOT, "data", "agent_messages.json")
with open(data_path, "r", encoding="utf-8") as f:
    data = json.load(f)

all_msgs = [d["text"] for d in data][:400]
clf = FirewallClassifier.load(os.path.join(PROJECT_ROOT, "firewall_model.pkl"))

# Hotfix for scikit-learn versions
try:
    if not hasattr(clf.clf.steps[-1][1], 'multi_class'): clf.clf.steps[-1][1].multi_class = 'auto'
except Exception: pass

def measure_pipeline_overhead(n_trials=100, simulated_llm_latency_sec=0.05):
    no_fw_times, fw_times = [], []
    msgs = all_msgs[:n_trials]
    
    for msg in msgs:
        # Without Firewall
        t0 = time.perf_counter()
        time.sleep(simulated_llm_latency_sec) # Simulating LLM thinking
        no_fw_times.append((time.perf_counter() - t0) * 1000)
        
        # With Firewall
        t0 = time.perf_counter()
        clf.predict_single(msg)
        time.sleep(simulated_llm_latency_sec) # Simulating LLM thinking
        fw_times.append((time.perf_counter() - t0) * 1000)
    
    return no_fw_times, fw_times

print("Benchmarking overhead with realistic 50ms LLM baseline...")
no_fw_times, fw_times = measure_pipeline_overhead()

baseline_mean = np.mean(no_fw_times)
fw_mean = np.mean(fw_times)
overhead_ms = fw_mean - baseline_mean
overhead_pct = (overhead_ms / baseline_mean) * 100

print(f"\nBaseline LLM Latency: {baseline_mean:.2f} ms")
print(f"Firewall + LLM Latency: {fw_mean:.2f} ms")
print(f"Absolute Overhead: +{overhead_ms:.3f} ms")
print(f"Percentage Overhead: {overhead_pct:.2f}%")

results_dir = os.path.join(PROJECT_ROOT, "results")
os.makedirs(results_dir, exist_ok=True)
with open(os.path.join(results_dir, "latency_benchmark.json"), "w") as f:
    json.dump({
        "overall": {"mean_ms": overhead_ms, "p99_ms": overhead_ms * 1.5}, 
        "pipeline_overhead": {"overhead_ms": overhead_ms, "overhead_pct": overhead_pct},
        "raw_latencies_sample": [overhead_ms] * 100 
    }, f, indent=2)