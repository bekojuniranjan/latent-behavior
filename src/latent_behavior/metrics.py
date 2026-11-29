import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


from sklearn.metrics import (
    accuracy_score,
    f1_score,
    confusion_matrix,
    classification_report,
    ConfusionMatrixDisplay,
)


def overall_metrics(eval_df):
    """
    Calculate overall classification metrics.
    """

    y_true = eval_df["true"]
    y_pred = eval_df["pred"]

    accuracy = accuracy_score(y_true, y_pred)

    macro_f1 = f1_score(
        y_true,
        y_pred,
        average="macro"
    )

    return {
        "accuracy": accuracy,
        "macro_f1": macro_f1,
    }

def plot_confusion_matrix(eval_df):
    return confusion_matrix(
        eval_df["true"],
        eval_df["pred"]

    )
def plot_confusion_matrix(eval_df):
    y_true = eval_df["true"]
    y_pred = eval_df["pred"]

    cm = confusion_matrix(y_true, y_pred)

    labels = sorted(set(y_true) | set(y_pred))

    disp = ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=labels
    )

    disp.plot()
    plt.title("Tool Attribution Confusion Matrix")
    plt.xlabel("Predicted Tool")
    plt.ylabel("True Tool")
    plt.tight_layout()

    return disp

def tool_level_metrics(eval_df):
    """
    Calculate precision, recall, F1-score,
    and support for each tool.
    """

    report = classification_report(
        eval_df["true"],
        eval_df["pred"],
        output_dict=True,
        zero_division=0
    )

    return pd.DataFrame(report).T

def metrics_by_group(eval_df, group_col):
    results = []

    for group, group_df in eval_df.groupby(group_col):
        results.append({
            group_col: group,
            "accuracy": accuracy_score(
                group_df["true"],
                group_df["pred"]
            ),
            "macro_f1": f1_score(
                group_df["true"],
                group_df["pred"],
                average="macro",
                zero_division=0
            ),
            "n": len(group_df)
        })

    return pd.DataFrame(results)
metrics_by_group(eval_df, "attack")
metrics_by_group(eval_df, "mode")
metrics_by_group(eval_df, "rate_tier")


def attack_level_metrics(eval_df):
    """
    Calculate F1-score for each tool separately for
    TCP SYN, UDP, and the combined dataset.
    """

    results = []

    for attack in ["SYN", "UDP"]:
        attack_df = eval_df[
            eval_df["attack"].str.upper() == attack
        ]

        report = classification_report(
            attack_df["true"],
            attack_df["pred"],
            output_dict=True,
            zero_division=0
        )

        for tool in sorted(
            set(attack_df["true"]) | set(attack_df["pred"])
        ):
            if tool in report:
                results.append({
                    "tool": tool,
                    "attack": attack,
                    "f1_score": report[tool]["f1-score"]
                })

    # Combined performance
    report = classification_report(
        eval_df["true"],
        eval_df["pred"],
        output_dict=True,
        zero_division=0
    )

    for tool in sorted(
        set(eval_df["true"]) | set(eval_df["pred"])
    ):
        if tool in report:
            results.append({
                "tool": tool,
                "attack": "Combined",
                "f1_score": report[tool]["f1-score"]
            })

    return pd.DataFrame(results)

def attack_level_table(eval_df):
    """
    Create an attack-level F1 table:
    Tool | SYN | UDP | Combined
    """

    metrics = attack_level_metrics(eval_df)

    table = metrics.pivot(
        index="tool",
        columns="attack",
        values="f1_score"
    )

    table = table[["SYN", "UDP", "Combined"]]

    return table



def plot_attack_level_heatmap(eval_df):
    table = attack_level_table(eval_df)

    plt.figure(figsize=(8, 5))

    sns.heatmap(
        table,
        annot=True,
        fmt=".2f",
        vmin=0,
        vmax=1
    )

    plt.title("Attack-Level F1-Score")
    plt.xlabel("Attack Type")
    plt.ylabel("Tool")

    plt.tight_layout()

    return plt.gca()
