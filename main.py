import pandas as pd
import os
import re
from pii_detection.deidentify import deidentify_column
from pii_detection.detect import detect_pii, PII_PATTERNS
from pii_detection.validation import compute_metrics

# Validators for each PII type
def is_valid_pii(pii_type, value):
    value = str(value).strip()
    if value.lower() == 'nan' or not value:
        return False
    if pii_type == 'aadhaar':
        return bool(re.fullmatch(r'\d{12}', value.replace(" ", "")))
    elif pii_type == 'pan':
        return bool(re.fullmatch(r'[A-Z]{5}[0-9]{4}[A-Z]', value.upper()))
    elif pii_type == 'creditcard':
        return bool(re.fullmatch(r'\d{16}', value.replace(" ", "")))
    elif pii_type == 'email':
        return bool(re.fullmatch(r"[^@]+@[^@]+\.[^@]+", value))
    return False

def main(input_file):
    df_orig = pd.read_csv(input_file)
    df_orig.columns = df_orig.columns.str.lower().str.replace(" ", "").str.replace("_", "")
    pii_columns = ['aadhaar', 'email', 'creditcard', 'pan']

    # Metrics lists
    y_true, y_pred = [], []

    # Masked DataFrame
    masked_df = pd.DataFrame(columns=pii_columns)

    for idx, row in df_orig.iterrows():
        masked_row = {}
        for pii_type in pii_columns:
            original_value = str(row[pii_type]).strip()
            valid_gt = is_valid_pii(pii_type, original_value)

            detected_values = detect_pii(original_value)
            detected_valid = any(is_valid_pii(pii_type, val) for val in detected_values)

            # Update metrics
            y_true.append(1 if valid_gt else 0)
            y_pred.append(1 if detected_valid else 0)

            # Mask value
            masked_row[pii_type] = deidentify_column(original_value, pii_type, idx + 1)
        masked_df.loc[idx] = masked_row

    # Compute metrics
    precision, recall, f1 = compute_metrics(y_true, y_pred)

    # Compute accuracy (only count valid ground truth)
    correct = sum([yt == yp for yt, yp in zip(y_true, y_pred)])
    total = len(y_true)
    accuracy = (correct / total) * 100 if total > 0 else 0

    # Print metrics
    print("Overall Metrics for the Dataset:")
    print(f"Precision: {precision*100:.2f}%")
    print(f"Recall:    {recall*100:.2f}%")
    print(f"F1 Score:  {f1*100:.2f}%")
    print(f"Accuracy:  {accuracy:.2f}%")

    # Save masked PII only
    os.makedirs('output', exist_ok=True)
    output_file = 'output/deidentified_dataset.csv'
    masked_df.to_csv(output_file, index=False)
    print(f"De-identified CSV saved to {output_file}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="PII Masking with Metrics")
    parser.add_argument("input_file", help="Path to input CSV file")
    args = parser.parse_args()
    main(args.input_file)
