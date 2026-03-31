import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error
import joblib
import os

def train():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(current_dir, 'dataset.csv')
    model_path = os.path.join(current_dir, 'model.joblib')

    print(f"Loading dataset from {dataset_path}...")
    df = pd.read_csv(dataset_path)

    # Features and target
    X = df[['num_tokens', 'num_syntax_errors', 'num_semantic_issues', 'num_dead_code', 'num_operations']]
    y = df['score']

    # Train Model
    print("Training Linear Regression...")
    model = LinearRegression()
    model.fit(X, y)

    # Test
    predictions = model.predict(X)
    mse = mean_squared_error(y, predictions)
    print(f"Training MSE: {mse}")

    # Save
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}.")

if __name__ == '__main__':
    train()
