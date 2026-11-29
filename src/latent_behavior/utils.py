import yaml
from pathlib import Path

def get_param(path='src/latent_behavior/params.yaml'):
    with open(path, 'r') as file:
        return yaml.safe_load(file)


def save_param(data, path):
    with open(path, 'w') as file:
        yaml.dump(data, file)

def dict_to_markdown(dict_data, key_name="Metric", val_name="Value"):
    lines = []
    lines.append(f"| {key_name} | {val_name} |")
    lines.append("| --- | --- |")

    for key, value in dict_data.items():
        lines.append(f"| {key} | {value} |")
    return lines


def write_summary(
    exp_path,
    overall_metrics_value,
    cm_path,
    tool_level_metrics,
    metrics_by_attack,
    metrics_by_mode,
    metrics_by_rate_pps,
    attack_level_table,
    attack_level_heat_map_path,
    
) -> None:
    lines = []
    lines.append("# Cross Validation Evaluation report")
    lines.append("")
    lines.append("### Overall Metrics Evaluation")
    lines.extend(dict_to_markdown(overall_metrics_value))

    lines.append("### Confusion Matrix")
    lines.append(f"\n![Confusion Matrix]({cm_path})\n")

    lines.append("\n\n### Tool Level Evaluation Metrics\n")
    lines.append(tool_level_metrics.to_markdown(index=True))

    lines.append("\n\n### Metrics Group by Attack\n")
    lines.append(metrics_by_attack.to_markdown(index=True))

    lines.append("\n\n### Metrics Group by Mode\n")
    lines.append(metrics_by_mode.to_markdown(index=True))

    lines.append("\n\n### Metrics Group by Rate Tier\n")
    lines.append(metrics_by_rate_pps.to_markdown(index=True))
    
    
    lines.append("\n\n### Attack Level F1-Score Value for each Tool\n")
    lines.append(attack_level_table.to_markdown(index=True))


    lines.append("### Attack Level Heatmap")
    lines.append(f"\n![Attack Level Heatmap]({attack_level_heat_map_path})\n")


    # lines.append(f"Tools: {', '.join(sorted(df['tool'].astype(str).unique()))}")
    # lines.append(f"Silhouette score: {silhouette:.4f}" if silhouette is not None else "Silhouette score: not available")
    # lines.append("")
    # lines.append("## Within-tool spread")
    # lines.append(within_df.to_markdown(index=False))
    # lines.append("")
    # lines.append("## Between-tool centroid distance")
    # lines.append(between_df.to_markdown(index=False) if not between_df.empty else "Not available.")
    # lines.append("")
    # lines.append("## Per-feature-family within-tool spread")
    # lines.append(family_df.to_markdown(index=False) if not family_df.empty else "Not available.")
    # lines.append("")
    # lines.append("Interpretation rule: a tool is well separated only when its distance to other tool centroids is larger than its own within-tool spread.")
    (Path(exp_path) / "summary.md").write_text("\n".join(lines), encoding="utf-8")