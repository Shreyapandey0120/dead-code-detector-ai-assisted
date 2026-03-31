from flask import Flask, request, jsonify, send_from_directory
from compiler.pipeline import CompilerPipeline
from ml.model import ModelPredictor
from explanation import generate_explanation
import os

app = Flask(__name__, static_folder='../frontend')
predictor = ModelPredictor()

@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory(app.static_folder, path)

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Invalid JSON"}), 400
        
    before_code = data.get("before_code", "")
    after_code = data.get("after_code", "")

    if not before_code.strip() or not after_code.strip():
        return jsonify({"error": "Both Original and Improved code fields must contain code to analyze."}), 400

    # Run compiler pipeline
    before_res = CompilerPipeline.compile(before_code)
    after_res = CompilerPipeline.compile(after_code)
    
    # Validation against random text / invalid strings
    if after_res["metrics"]["num_tokens"] < 10 and after_res["metrics"]["num_syntax_errors"] > 0:
        return jsonify({"error": "Improved code appears to be nonsensical or not valid C. Please provide proper code."}), 400
    
    # Predict score using ML model
    b_score = predictor.predict_score(before_res.get("metrics", {}))
    a_score = predictor.predict_score(after_res.get("metrics", {}))
    
    # Store scores inside the metrics dictionary
    before_res["metrics"]["predicted_score"] = b_score
    after_res["metrics"]["predicted_score"] = a_score
    
    # Extract issues for logic checking
    b_issues = before_res.get("issues", [])
    a_issues = after_res.get("issues", [])

    # Generate explanation
    explanation = generate_explanation(before_res["metrics"], after_res["metrics"], b_issues, a_issues)

    return jsonify({
        "before": before_res,
        "after": after_res,
        "explanation": explanation
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
