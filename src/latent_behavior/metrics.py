import pandas as pd
import matplotlib.pyplot as plt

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
