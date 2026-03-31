def generate_explanation(before_metrics, after_metrics, before_issues, after_issues):
    """
    Generates a human-readable English explanation comparing before and after code.
    """
    explanation = []
    
    # Analyze Before Code
    b_syntax = before_metrics.get("num_syntax_errors", 0)
    b_semantic = before_metrics.get("num_semantic_issues", 0)
    b_dead_code = before_metrics.get("num_dead_code", 0)
    
    if b_syntax > 0:
        explanation.append(f"Your original code had {b_syntax} syntax errors.")
    if b_semantic > 0:
        explanation.append("There were semantic issues like undeclared or unused variables.")
    if b_dead_code > 0:
        explanation.append("I found unreachable or redundant dead code in your original logic.")
        
    if not explanation:
        explanation.append("Your original code was structurally quite clean.")

    # Analyze Improvement
    a_score = after_metrics.get("predicted_score", 0)
    b_score = before_metrics.get("predicted_score", 0)
    
    if a_score > b_score:
        explanation.append(f"After formatting and improvements, the code quality score increased from {b_score} to {a_score}.")
        if after_metrics.get("num_dead_code", 0) == 0 and b_dead_code > 0:
            explanation.append("The dead code has been successfully removed.")
        if after_metrics.get("num_semantic_issues", 0) == 0 and b_semantic > 0:
            explanation.append("Semantic issues and missing declarations have been resolved.")
    elif a_score == b_score and a_score > 80:
        explanation.append("The improved code maintains the high quality of the original code, but provides a cleaner structure.")
    else:
        explanation.append("The differences between the original and improved versions are structural, keeping the overall logic intact.")

    explanation.append("The updated code is cleaner and more efficient.")
    
    return " ".join(explanation)
