"""Release criteria shared by local evaluation, tests and the SageMaker pipeline.

Macro F1 treats all four categories equally. The lowest per-class recall stops a
model that does well overall but keeps missing one kind of complaint.
"""

MIN_MACRO_F1 = 0.75
MIN_CLASS_RECALL = 0.60


def passes(report):
    metrics = report["multiclass_classification_metrics"]
    return (metrics["macro_f1"]["value"] >= MIN_MACRO_F1
            and metrics["min_class_recall"]["value"] >= MIN_CLASS_RECALL)
