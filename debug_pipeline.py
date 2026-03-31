import sys
import os

# Ensure backend module is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from backend.compiler.pipeline import CompilerPipeline
from backend.ml.model import ModelPredictor

original_code = """
int main() {
    int a = 10;
    int b = 20;
    int x;
    
    c = a + b * d;
    
    int unused_var = 50;
    
    a = a;
    
    if (a < 50) {
        printf("Hello");
        return 0;
        
        b = b + 1;
    }
    
    return 1;
}
"""

improved_code = """
int main() {
    int a = 10;
    int b = 20;
    int c;
    int d = 5;
    
    c = a + b * d;
    
    if (a < 50) {
        printf("Hello");
        return 0;
    }
    
    return 1;
}
"""

print("Original:")
res1 = CompilerPipeline.compile(original_code)
print("Metrics:", res1.get('metrics'))
print("Errors:", res1.get('syntax_errors'), res1.get('lexical_errors'))
print("Issues:", len(res1.get('issues', [])))

print("\nImproved:")
res2 = CompilerPipeline.compile(improved_code)
print("Metrics:", res2.get('metrics'))
print("Errors:", res2.get('syntax_errors'), res2.get('lexical_errors'))
print("Issues:", len(res2.get('issues', [])))

predictor = ModelPredictor()
print("Original Base Score:", predictor.predict_score(res1.get('metrics')))
print("Improved Score:", predictor.predict_score(res2.get('metrics')))
