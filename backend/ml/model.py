import joblib
import os
import pandas as pd

class ModelPredictor:
    def __init__(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        model_path = os.path.join(current_dir, 'model.joblib')
        try:
            self.model = joblib.load(model_path)
        except Exception as e:
            print(f"Failed to load model from {model_path}: {e}")
            self.model = None

    def predict_score(self, metrics):
        """
        metrics dict should have:
        num_tokens, num_syntax_errors, num_semantic_issues, num_dead_code, num_operations
        """
        if not self.model:
            return 0
        
        # Create a df explicitly for prediction
        df = pd.DataFrame([{
            'num_tokens': metrics.get('num_tokens', 0),
            'num_syntax_errors': metrics.get('num_syntax_errors', 0),
            'num_semantic_issues': metrics.get('num_semantic_issues', 0),
            'num_dead_code': metrics.get('num_dead_code', 0),
            'num_operations': metrics.get('num_operations', 0)
        }])
        
        try:
            score = self.model.predict(df)[0]
            
            # Massive structural penalties for syntax errors
            syntax_errors = df['num_syntax_errors'][0]
            if syntax_errors > 0:
                score -= (syntax_errors * 15)  # 15 point penalty per syntax error
                
            # Penalty for missing basic C structure (no operations)
            if df['num_operations'][0] == 0:
                score -= 50
                
            # Ensure score is within valid bounds for UI (0-100)
            return max(0, min(100, int(score)))
        except Exception as e:
            print(f"Prediction Error: {e}")
            return 0
