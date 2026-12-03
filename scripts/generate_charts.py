"""Generate publication-quality competition charts from verified benchmark JSON files."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)


def setup_style() -> None:
    plt.rcParams.update({
        "figure.facecolor": "#0d1117",
        "axes.facecolor": "#161b22",
        "axes.edgecolor": "#30363d",
        "axes.labelcolor": "#e6edf3",
        "text.color": "#e6edf3",
        "xtick.color": "#8b949e",
        "ytick.color": "#8b949e",
        "grid.color": "#21262d",
        "grid.linestyle": "--",
        "grid.linewidth": 0.7,
        "font.sans-serif": ["DejaVu Sans", "Arial", "Helvetica"],
        "font.size": 10,
    })


def chart_benchmark_delta() -> None:
    matrix = json.loads((ROOT / "results" / "stage1" / "benchmark_matrix.json").read_text())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"width_ratios": [1.35, 1.0]})
    fig.suptitle(
        "Statute: Exact-Match Compliance Delta & Out-of-Distribution Generalization",
        fontsize=14.5, fontweight="bold", y=0.97, color="#ffffff"
    )

    # Panel 1: Exact Match (M4) across arms and splits
    labels = [
        "Hosted Gemma-4-26B\n(untuned, dev n=600)",
        "A1 End-to-End\n(Gemma4-e2b, dev n=120)",
        "A2 Prompt+Rules\n(Gemma4-e2b, dev n=120)",
        "A0 Regex Rules\n(Fresh Unseen, n=600)",
        "A3v2 Prompt Hybrid\n(Gemma4-e2b, dev n=120)",
        "A0 Regex Rules\n(Dev Subset, n=120)",
        "A4 Fine-Tuned 4B\n(Fresh Unseen, n=600)",
        "A4 Fine-Tuned 4B\n(Dev Subset, n=120)",
    ]
    values = [
        matrix["hosted_gemma4_26b_dev600"]["M4_invoice_exact"] * 100,
        matrix["stage0_arms"]["A1_gemma4_e2b"]["M4_invoice_exact"] * 100,
        matrix["stage0_arms"]["A2_gemma4_e2b"]["M4_invoice_exact"] * 100,
        matrix["A0_rules_hidden_v2_600"]["M4_invoice_exact"] * 100,
        matrix["stage0_arms"]["A3v2_gemma4_e2b"]["M4_invoice_exact"] * 100,
        matrix["A0_rules_dev120"]["M4_invoice_exact"] * 100,
        matrix["A4_qwen4b_hidden_v2_600"]["M4_invoice_exact"] * 100,
        matrix["A4_qwen4b_dev120"]["M4_invoice_exact"] * 100,
    ]
    colors = [
        "#6e7681", "#6e7681", "#6e7681", "#f85149",
        "#d29922", "#58a6ff", "#2ea043", "#3fb950"
    ]

    y = np.arange(len(labels))
    bars = ax1.barh(y, values, color=colors, height=0.62, edgecolor="#30363d", linewidth=0.8)
    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=9.2)
    ax1.set_xlim(0, 108)
    ax1.set_xlabel("M4 Invoice Exact Match (%)", fontweight="bold")
    ax1.set_title("Exact Match Accuracy (Dev vs Unseen Hidden Templates)", fontsize=11.5, pad=10, color="#c9d1d9")
    ax1.grid(axis="x", alpha=0.6)
    ax1.set_axisbelow(True)

    for bar, val in zip(bars, values):
        ax1.text(val + 1.5, bar.get_y() + bar.get_height() / 2, f"{val:.1f}%", va="center", fontsize=9.2, fontweight="bold", color="#e6edf3")

    ax1.annotate(
        "+63.3 pp on 600 unseen\ninvoices (95% CI +59.2 to +67.5)",
        xy=(85.7, 6), xytext=(48, 3.8),
        arrowprops=dict(arrowstyle="->", color="#3fb950", lw=1.6),
        fontsize=9.2, fontweight="bold", color="#3fb950",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#0d1117", edgecolor="#3fb950", alpha=0.9)
    )

    # Panel 2: Multi-Metric Comparison on Dev Subset (n=120)
    metrics_labels = ["Verdict\nAccuracy", "Code\nMacro F1", "Invoice\nExact (M4)", "False Pos.\n(lower=better)", "False Neg.\n(lower=better)"]
    a3v2_vals = [
        matrix["stage0_arms"]["A3v2_gemma4_e2b"]["verdict_accuracy"] * 100,
        matrix["stage0_arms"]["A3v2_gemma4_e2b"]["M3_code_macro_f1"] * 100,
        matrix["stage0_arms"]["A3v2_gemma4_e2b"]["M4_invoice_exact"] * 100,
        matrix["stage0_arms"]["A3v2_gemma4_e2b"]["M5_false_positive_rate"] * 100,
        matrix["stage0_arms"]["A3v2_gemma4_e2b"]["M6_false_negative_rate"] * 100,
    ]
    a0_vals = [
        matrix["A0_rules_dev120"]["verdict_accuracy"] * 100,
        matrix["A0_rules_dev120"]["M3_code_macro_f1"] * 100,
        matrix["A0_rules_dev120"]["M4_invoice_exact"] * 100,
        matrix["A0_rules_dev120"]["M5_false_positive_rate"] * 100,
        matrix["A0_rules_dev120"]["M6_false_negative_rate"] * 100,
    ]
    a4_vals = [
        matrix["A4_qwen4b_dev120"]["verdict_accuracy"] * 100,
        matrix["A4_qwen4b_dev120"]["M3_code_macro_f1"] * 100,
        matrix["A4_qwen4b_dev120"]["M4_invoice_exact"] * 100,
        matrix["A4_qwen4b_dev120"]["M5_false_positive_rate"] * 100,
        matrix["A4_qwen4b_dev120"]["M6_false_negative_rate"] * 100,
    ]

    x = np.arange(len(metrics_labels))
    w = 0.25
    ax2.bar(x - w, a3v2_vals, width=w, label="A3v2 (Untuned LLM)", color="#d29922", edgecolor="#30363d")
    ax2.bar(x, a0_vals, width=w, label="A0 (Regex Rules)", color="#58a6ff", edgecolor="#30363d")
    b3 = ax2.bar(x + w, a4_vals, width=w, label="A4 (Fine-Tuned Qwen3.5-4B)", color="#3fb950", edgecolor="#30363d")
    for bar, val in zip(b3, a4_vals):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 1.5, f"{val:.1f}%", ha="center", fontsize=8.3, fontweight="bold", color="#3fb950")

    ax2.set_xticks(x)
    ax2.set_xticklabels(metrics_labels, fontsize=8.5)
    ax2.set_ylim(0, 122)
    ax2.set_ylabel("Percentage (%)", fontweight="bold")
    ax2.set_title("End-to-End Audit Reliability Profile (Dev n=120)", fontsize=11.5, pad=10, color="#c9d1d9")
    ax2.legend(loc="upper right", frameon=True, facecolor="#0d1117", edgecolor="#30363d", fontsize=8.5)
    ax2.grid(axis="y", alpha=0.6)
    ax2.set_axisbelow(True)

    fig.text(
        0.5, 0.015,
        "Fresh Unseen = hidden_v2: 600 newly generated held-out invoices with reserved layouts and state pairs (seed 4242), never used for training or tuning; both arms scored on identical IDs.",
        ha="center", fontsize=8.3, color="#8b949e"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    plt.savefig(ASSETS / "benchmark_delta.png", dpi=200)
    plt.close(fig)


def chart_scaling_laws() -> None:
    fleet = json.loads((ROOT / "results" / "stage1" / "autoscientist_fleet_summary.json").read_text())
    order = [
        "Qwen/Qwen3.5-4B",
        "Qwen/Qwen3.5-9B",
        "Qwen/Qwen3.6-35B-A3B",
        "google/gemma-4-31B-it",
        "meta-llama/Llama-3.3-70B-Instruct-Reference",
    ]
    by_model = {r["model"]: r for r in fleet}
    rows_map = {
        "Qwen/Qwen3.5-4B": 3939,
        "Qwen/Qwen3.5-9B": 8933,
        "Qwen/Qwen3.6-35B-A3B": 13920,
        "google/gemma-4-31B-it": 55348,
        "meta-llama/Llama-3.3-70B-Instruct-Reference": 53794,
    }
    params_map = {
        "Qwen/Qwen3.5-4B": 4.0,
        "Qwen/Qwen3.5-9B": 9.0,
        "Qwen/Qwen3.6-35B-A3B": 35.0,
        "google/gemma-4-31B-it": 31.0,
        "meta-llama/Llama-3.3-70B-Instruct-Reference": 70.0,
    }
    short_names = [
        "Qwen3.5-4B\n(4B Dense)",
        "Qwen3.5-9B\n(9B Deep LoRA)",
        "Qwen3.6-35B\n(35B MoE / 3B)",
        "Gemma-4-31B\n(31B Dense)",
        "Llama-3.3-70B\n(70B Dense)",
    ]

    win_rates = [by_model[m]["best_win_rate"] * 100 for m in order]
    train_rows = [rows_map[m] for m in order]
    ranks = [int(by_model[m]["best_hyperparams"]["lora_r"]) for m in order]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.5, 5.8))
    fig.suptitle(
        "Cross-Architecture AutoScientist Fleet (8x H100 Hyperparameter Optimization)",
        fontsize=14.5, fontweight="bold", y=0.97, color="#ffffff"
    )

    palette = ["#3fb950", "#58a6ff", "#a371f7", "#f78166", "#d29922"]
    x = np.arange(len(short_names))
    bars = ax1.bar(x, win_rates, color=palette, width=0.56, edgecolor="#30363d")
    ax1.set_xticks(x)
    ax1.set_xticklabels(short_names, fontsize=8.8)
    ax1.set_ylim(0, 102)
    ax1.set_ylabel("AutoScientist Relative Win Rate vs Base (%)", fontweight="bold")
    ax1.set_title("Relative Uplift Over Untuned Base Model", fontsize=11.5, pad=10, color="#c9d1d9")
    ax1.grid(axis="y", alpha=0.6)
    ax1.set_axisbelow(True)
    for bar, val, r in zip(bars, win_rates, ranks):
        ax1.text(bar.get_x() + bar.get_width() / 2, val + 1.8, f"{val:.2f}%\n(r={r})", ha="center", fontsize=8.8, fontweight="bold")

    # Panel 2: Dataset Scale & Parameter Space Bubble Chart
    sizes = [max(180, p * 22) for p in [params_map[m] for m in order]]
    ax2.scatter(train_rows, win_rates, s=sizes, c=palette, alpha=0.85, edgecolors="#ffffff", linewidth=1.3)
    offsets = [(0, 14), (1800, 10), (1800, 10), (-15000, -24), (-16000, 22)]
    for m, name, tr, wr, off in zip(order, ["Qwen3.5-4B (4B)", "Qwen3.5-9B (9B)", "Qwen3.6-35B MoE", "Gemma-4-31B (31B)", "Llama-3.3-70B (70B)"], train_rows, win_rates, offsets):
        ax2.annotate(
            f"{name}\n{tr:,} rows | {wr:.1f}%",
            xy=(tr, wr), xytext=(tr + off[0], wr + off[1] * 0.45),
            fontsize=8.5, fontweight="bold", color="#e6edf3"
        )
    ax2.set_xlim(0, 65000)
    ax2.set_ylim(20, 100)
    ax2.set_xlabel("Training Dataset Rows (Seed -> Augmented -> Localized)", fontweight="bold")
    ax2.set_ylabel("Adaption Win Rate vs Base (%)", fontweight="bold")
    ax2.set_title("Scale Frontier: Model Parameters, Dataset Size & LoRA Capacity", fontsize=11.5, pad=10, color="#c9d1d9")
    ax2.grid(True, alpha=0.5)
    ax2.set_axisbelow(True)

    fig.text(
        0.5, 0.015,
        "Smaller 4B/9B dense models achieve massive JSON-schema uplift (+86.9% / +55.5%); 31B/70B adapters trained on 53k-55k multilingual/domain-augmented invoices.",
        ha="center", fontsize=8.5, color="#8b949e"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    plt.savefig(ASSETS / "scaling_laws.png", dpi=200)
    plt.close(fig)


def chart_sovereign_pipeline() -> None:
    stages = [
        "Verified Seed SFT\n(100% Pure GST)\nb5d766bd",
        "Augment Batch 1\n(GST + Reg. Mix)\n087d7f9a",
        "Augment Batch 2\n(MoE Scale Mix)\ndfd9be69",
        "South/West Localize\n(kn, te, gu)\n5698e750",
        "Large Domain Aug.\n(70B Training)\ndb7f22b5",
        "North/Central Localize\n(hi, ta, mr)\n9f3c28b3",
    ]
    counts = [3939, 8933, 13920, 53506, 53794, 55348]
    colors = ["#58a6ff", "#388bfd", "#a371f7", "#2ea043", "#d29922", "#3fb950"]

    fig, ax = plt.subplots(figsize=(12.5, 5.2))
    fig.suptitle(
        "Adaption Cloud Training Corpus Progression (Seed + Augmentation + Localization)",
        fontsize=14, fontweight="bold", y=0.96, color="#ffffff"
    )

    x = np.arange(len(stages))
    bars = ax.bar(x, counts, color=colors, width=0.58, edgecolor="#30363d")
    ax.set_xticks(x)
    ax.set_xticklabels(stages, fontsize=8.8)
    ax.set_ylim(0, 64000)
    ax.set_ylabel("Dataset Rows Processed", fontweight="bold")
    ax.set_title("From 3,939 Canonical Zero-Leakage GST Seed Rows to 55k-Scale Multilingual & Regularization Corpora", fontsize=10.5, pad=10, color="#c9d1d9")
    ax.grid(axis="y", alpha=0.6)
    ax.set_axisbelow(True)

    for bar, val in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, val + 1200, f"{val:,}", ha="center", fontsize=9.5, fontweight="bold")

    plt.tight_layout(rect=[0, 0.02, 1, 0.92])
    plt.savefig(ASSETS / "sovereign_pipeline.png", dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    setup_style()
    chart_benchmark_delta()
    chart_scaling_laws()
    chart_sovereign_pipeline()
    print("Generated 3 charts in docs/assets/:")
    for p in sorted(ASSETS.glob("*.png")):
        print(f"  - {p.name} ({p.stat().st_size:,} bytes)")
