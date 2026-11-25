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
breakpoint()

def plot_confusion_matrix(eval_df, output_path):

    y_true = eval_df["true"]
    y_pred = eval_df["pred"]

    cm = confusion_matrix(y_true, y_pred)

    disp = ConfusionMatrixDisplay(
        confusion_matrix=cm
    )

    disp.plot(
        xticks_rotation="vertical"
    )

    plt.title("Tool Attribution Confusion Matrix")
    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()

    return cm
