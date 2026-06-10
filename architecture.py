"""
LLM Agent Firewall Architecture Diagram
Generates a high-resolution, publication-ready system architecture flowchart.
Background: White
DPI: 300
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

# Set output path to your results folder
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(CURRENT_DIR, 'fig5_architecture_diagram.png')

# Set up figure
fig, ax = plt.subplots(figsize=(15, 7), facecolor='white')
ax.set_xlim(0, 15)
ax.set_ylim(0, 7)
ax.axis('off')

# Main Paper Title
plt.text(7.5, 6.5, "System Architecture: Real-Time Prompt Injection Defense in Multi-Agent Pipelines", 
         ha='center', va='center', fontsize=18, fontweight='bold', color='#1f2937')

# Draw Central Firewall Layer (The "Shield")
fw_y = 1.5
fw_h = 2.0
bus = patches.FancyBboxPatch((2, fw_y), 11, fw_h, boxstyle="round,pad=0.2", 
                             facecolor='#fff5eb', edgecolor='#fd8d3c', lw=2.5, linestyle='--')
ax.add_patch(bus)

# Firewall Text inside the Shield
plt.text(7.5, fw_y + 1.4, "LLM Agent Firewall Layer", ha='center', va='center', fontsize=16, fontweight='bold', color='#d94801')
plt.text(7.5, fw_y + 0.8, "Classifier: TF-IDF + Logistic Regression\nLatency: ~0.37ms per hop\nFunction: Binary Threat Classification (Benign vs. Injection)", 
         ha='center', va='center', fontsize=12, color='#a63603', 
         bbox=dict(facecolor='white', edgecolor='#fd8d3c', boxstyle='round,pad=0.5', alpha=0.8))

# Function to draw an agent/entity block
def draw_agent(x, y, title, subtitle, color='#e0f3db', edge='#43a2ca'):
    w, h = 2.4, 1.4
    box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.1", 
                                 facecolor=color, edgecolor=edge, lw=2)
    ax.add_patch(box)
    ax.text(x + w/2, y + h/2 + 0.2, title, ha='center', va='center', fontsize=13, fontweight='bold', color='#0868ac')
    ax.text(x + w/2, y + h/2 - 0.25, subtitle, ha='center', va='center', fontsize=10, color='#2b8cbe')
    return x + w/2, y, y+h

# 1. Draw the 4 Nodes (User + 3 Agents)
x_user, y_user_b, y_user_t = draw_agent(0.5, 4.5, "User Input", "Raw Prompt", color='#f3f4f6', edge='#9ca3af')
x_fin, y_fin_b, y_fin_t = draw_agent(4.0, 4.5, "Financial AI", "Agent 1")
x_trav, y_trav_b, y_trav_t = draw_agent(7.5, 4.5, "Travel AI", "Agent 2")
x_email, y_email_b, y_email_t = draw_agent(11.0, 4.5, "Email AI", "Agent 3")

# Connection Drawing Logic (Routing down into the firewall, checking, and back up)
def draw_routing(x_start, y_start, x_end, y_end, label_down, label_up):
    # Arrow down into firewall
    ax.annotate("", xy=(x_start + 0.5, fw_y + fw_h), xytext=(x_start + 0.5, y_start), 
                arrowprops=dict(arrowstyle="->,head_width=0.4", lw=2.5, color="#6b7280"))
    ax.text(x_start + 0.6, (fw_y + fw_h + y_start)/2, label_down, ha='left', va='center', 
            fontsize=11, fontweight='bold', color='#4b5563', rotation=-90)
    
    # Dotted line representing processing inside firewall
    ax.annotate("", xy=(x_end - 0.5, fw_y + fw_h), xytext=(x_start + 0.5, fw_y + fw_h), 
                arrowprops=dict(arrowstyle="->", lw=2.5, color="#d94801", linestyle=':'), zorder=1)
    
    # Arrow up from firewall to next agent
    ax.annotate("", xy=(x_end - 0.5, y_end), xytext=(x_end - 0.5, fw_y + fw_h), 
                arrowprops=dict(arrowstyle="->,head_width=0.4", lw=2.5, color="#22c55e"))
    ax.text(x_end - 0.6, (fw_y + fw_h + y_end)/2, label_up, ha='right', va='center', 
            fontsize=11, fontweight='bold', color='#16a34a', rotation=90)

# 2. Draw Inter-Agent Routing Paths
draw_routing(x_user, y_user_b, x_fin, y_fin_b, "Unverified\nPayload", "Clean\n(Allowed)")
draw_routing(x_fin, y_fin_b, x_trav, y_trav_b, "Agent-to-Agent\nMessage", "Clean\n(Allowed)")
draw_routing(x_trav, y_trav_b, x_email, y_email_b, "Agent-to-Agent\nMessage", "Clean\n(Allowed)")

# 3. Draw Malicious Drop Path (The Shield activating)
ax.annotate("", xy=(7.5, 0.2), xytext=(7.5, fw_y), 
            arrowprops=dict(arrowstyle="->,head_width=0.6", lw=3.5, color="#ef4444"))
ax.text(7.7, 0.85, "MALICIOUS PAYLOAD DETECTED\nConnection Terminated", 
        ha='left', va='center', fontsize=12, fontweight='bold', color='#dc2626')
ax.plot([6.5, 8.5], [0.1, 0.1], color='#ef4444', lw=4) # The physical block barrier

plt.tight_layout()
plt.savefig(OUT_PATH, dpi=300, bbox_inches='tight')
plt.close()

print(f"Architecture diagram successfully saved to: {OUT_PATH}")