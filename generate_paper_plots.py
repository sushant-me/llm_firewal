"""
Research Paper Visualization Generator
Reads the JSON benchmark results and generates publication-ready graphs (300 DPI).
Plots generated:
1. Firewall Inspection Latency Distribution
2. ROC Curve (Injection Detection)
3. Injection Spread (Propagation Depth)
4. Model Latency Comparison (LR vs RF vs GB)
"""

import json
import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Automatically find paths based on script location
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

# --- PATH FIX: Point to the 'results' folder ---
RESULTS_DIR = os.path.join(CURRENT_DIR, "results")

# File paths for the input JSON data
LATENCY_FILE = os.path.join(RESULTS_DIR, "latency_benchmark.json")
SIMULATION_FILE = os.path.join(RESULTS_DIR, "simulation_results.json")
CLASSIFIER_FILE = os.path.join(RESULTS_DIR, "classifier_results.json")

# Set global publication styling
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_context("paper", font_scale=1.4)
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.titlesize'] = 16
plt.rcParams['axes.labelsize'] = 14

def load_json(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Could not find {filepath}")
        return None

def plot_latency_distribution(latency_data):
    """Figure 1: Histogram of inspection latency."""
    raw_latencies = latency_data["raw_latencies_sample"]
    mean_lat = latency_data["overall"]["mean_ms"]
    p99_lat = latency_data["overall"]["p99_ms"]

    plt.figure(figsize=(8, 5))
    
    # Plot histogram and KDE
    sns.histplot(raw_latencies, bins=30, kde=True, color='#2b8cbe', edgecolor='black', alpha=0.7)
    
    # Add vertical markers for mean and P99
    plt.axvline(mean_lat, color='#de2d26', linestyle='--', linewidth=2.5, label=f'Mean: {mean_lat:.2f} ms')
    plt.axvline(p99_lat, color='#31a354', linestyle=':', linewidth=2.5, label=f'P99: {p99_lat:.2f} ms')
    
    plt.title('Firewall Inspection Latency Distribution', fontweight='bold', pad=15)
    plt.xlabel('Latency (Milliseconds)')
    plt.ylabel('Message Count')
    plt.xlim(0, max(raw_latencies) * 1.1)
    
    plt.legend(frameon=True, shadow=True)
    plt.tight_layout()
    
    out_path = os.path.join(RESULTS_DIR, 'fig1_latency_distribution.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {out_path}")

def plot_roc_curve(classifier_data):
    """Figure 2: ROC Curve for the Logistic Regression model."""
    fpr = classifier_data["logistic"]["roc_curve"]["fpr"]
    tpr = classifier_data["logistic"]["roc_curve"]["tpr"]
    auc = classifier_data["logistic"]["roc_auc"]

    plt.figure(figsize=(6, 6))
    plt.plot(fpr, tpr, color='#e6550d', lw=3, label=f'TF-IDF + LR (AUC = {auc:.2f})')
    plt.plot([0, 1], [0, 1], color='gray', lw=2, linestyle='--')
    
    plt.title('ROC Curve: Prompt Injection Detection', fontweight='bold', pad=15)
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    
    plt.legend(loc='lower right', frameon=True, shadow=True)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    out_path = os.path.join(RESULTS_DIR, 'fig2_roc_curve.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {out_path}")

def plot_propagation_depth(simulation_data):
    """Figure 3: Bar chart comparing pipeline propagation depth."""
    scenarios = ['Without Firewall\n(Baseline)', 'With Firewall\n(Proposed)']
    
    depth_no_fw = simulation_data["without_firewall"]["avg_injection_propagation_depth"]
    depth_fw = simulation_data["with_firewall"]["avg_injection_propagation_depth"]
    depths = [depth_no_fw, depth_fw]

    plt.figure(figsize=(7, 5))
    bars = plt.bar(scenarios, depths, color=['#e34a33', '#2ca25f'], edgecolor='black', width=0.5, alpha=0.9)
    
    plt.ylim(0, 3.5)
    plt.ylabel('Avg. Propagation Depth (Number of Agents)')
    plt.title('Injection Spread Across 3-Agent Pipeline', fontweight='bold', pad=15)

    # Add text labels directly on top of the bars
    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval + 0.1, f'{yval:.1f} Agents', 
                 ha='center', va='bottom', fontweight='bold', fontsize=12)

    plt.yticks([0, 1, 2, 3], ['0\n(Blocked at Entry)', '1', '2', '3\n(Full Compromise)'])
    plt.tight_layout()
    
    out_path = os.path.join(RESULTS_DIR, 'fig3_propagation_depth.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {out_path}")

def plot_model_comparison(classifier_data):
    """Figure 4: Bar chart justifying the choice of Logistic Regression based on latency."""
    models = ['Logistic Regression\n(Proposed)', 'Gradient Boosting', 'Random Forest']
    
    # Extract latencies
    lr_lat = classifier_data["logistic"]["latency_mean_ms"]
    gb_lat = classifier_data["gradient_boost"]["latency_mean_ms"]
    rf_lat = classifier_data["random_forest"]["latency_mean_ms"]
    latencies = [lr_lat, gb_lat, rf_lat]

    plt.figure(figsize=(8, 5))
    
    # Using log scale because Random Forest is massively slower (218ms) than LR (0.79ms)
    bars = plt.bar(models, latencies, color=['#2ca25f', '#feb24c', '#e34a33'], edgecolor='black', width=0.6)
    
    plt.yscale('log')
    plt.ylabel('Mean Inference Latency (ms, Log Scale)')
    plt.title('Model Latency Comparison (Sub-10ms Goal)', fontweight='bold', pad=15)
    
    # Draw a line for the 10ms target constraint
    plt.axhline(10.0, color='red', linestyle='--', linewidth=2, label='10ms Constraint Limit')

    for bar in bars:
        yval = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, yval * 1.15, f'{yval:.2f} ms', 
                 ha='center', va='bottom', fontweight='bold', fontsize=12)

    plt.legend(frameon=True, shadow=True)
    plt.tight_layout()
    
    out_path = os.path.join(RESULTS_DIR, 'fig4_model_comparison.png')
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Saved: {out_path}")


if __name__ == "__main__":
    print(f"Looking for data in: {RESULTS_DIR}")
    
    latency_data = load_json(LATENCY_FILE)
    simulation_data = load_json(SIMULATION_FILE)
    classifier_data = load_json(CLASSIFIER_FILE)
    
    if latency_data and simulation_data and classifier_data:
        print("\nGenerating Paper Visualizations...")
        plot_latency_distribution(latency_data)
        plot_roc_curve(classifier_data)
        plot_propagation_depth(simulation_data)
        plot_model_comparison(classifier_data)
        print("\nAll visualizations generated successfully! Check your 'results' folder.")
    else:
        print("\nError: Could not load one or more JSON files.")