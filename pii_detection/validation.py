# pii_detection/validation.py
from sklearn.metrics import precision_score, recall_score, f1_score

def flatten_for_metrics(df, pii_keys):
    y_true = []
    y_pred = []

    for index, row in df.iterrows():
        for pii_type in pii_keys:
            gt = row['ground_truth'].get(pii_type, [])
            detected = row['detected_pii'].get(pii_type, [])

            # Mark presence as 1, absence as 0
            y_true.extend([1]*len(gt))
            y_pred.extend([1 if item in detected else 0 for item in gt])

    return y_true, y_pred

def compute_metrics(y_true, y_pred):
    if len(y_true) == 0:
        return 0, 0, 0
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    return precision, recall, f1
