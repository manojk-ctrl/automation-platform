from flask import Flask, request, send_file
import pandas as pd
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def validate_data(df):
    errors = []

    # 1. Missing values
    if df.isnull().values.any():
        errors.append("Missing values detected")

    # 2. Duplicate rows
    if df.duplicated().any():
        errors.append("Duplicate rows found")

    # 3. Negative values (numeric columns)
    numeric_cols = df.select_dtypes(include=['number']).columns
    for col in numeric_cols:
        if (df[col] < 0).any():
            errors.append(f"Negative values found in column: {col}")

    # 4. Example logic (Sales vs Collection mismatch)
    if 'Sales' in df.columns and 'Collection' in df.columns:
        mismatch = df[df['Sales'] != df['Collection']]
        if not mismatch.empty:
            errors.append(f"{len(mismatch)} mismatch rows in Sales vs Collection")

    return errors

@app.route("/upload", methods=["POST"])
def upload_file():
    file = request.files["file"]
    
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    df = pd.read_excel(filepath)

    # 🔥 VALIDATION
    errors = validate_data(df)

    # Add AI remark column
    df["AI_Remark"] = "OK"

    if errors:
        df["AI_Remark"] = "Check Issues"

        error_report = pd.DataFrame({"Errors": errors})
        error_path = os.path.join(OUTPUT_FOLDER, "error_report.xlsx")
        error_report.to_excel(error_path, index=False)

    output_path = os.path.join(OUTPUT_FOLDER, "processed.xlsx")
    df.to_excel(output_path, index=False)

    return send_file(output_path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)