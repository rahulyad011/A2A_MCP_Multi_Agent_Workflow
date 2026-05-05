"""Offline training script for Iris Classifier model."""
import pickle
import sys
from pathlib import Path

import numpy as np
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(project_root))


def main():
    """Train the Iris Classifier model offline."""
    print("=" * 60)
    print("🌺 Iris Classifier - Model Training")
    print("=" * 60)
    print()
    
    # Model configuration
    model_path = Path(__file__).parent / "models" / "iris_rf_model.pkl"
    n_estimators = 100
    random_state = 42
    
    # Ensure model directory exists
    model_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Load Iris dataset
    print("Loading Iris dataset...")
    iris = load_iris()
    X, y = iris.data, iris.target
    feature_names = ['sepal_length', 'sepal_width', 'petal_length', 'petal_width']
    class_names = ['setosa', 'versicolor', 'virginica']
    
    # Split data
    print("Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=random_state
    )
    
    # Train Random Forest
    print("Training Random Forest classifier...")
    print(f"  - Number of trees: {n_estimators}")
    print(f"  - Random state: {random_state}")
    print()
    
    model = RandomForestClassifier(
        n_estimators=n_estimators,
        random_state=random_state,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Evaluate
    train_score = model.score(X_train, y_train)
    test_score = model.score(X_test, y_test)
    
    print(f"Training accuracy: {train_score:.4f}")
    print(f"Test accuracy: {test_score:.4f}")
    print()
    
    # Save model
    print(f"Saving model to {model_path}...")
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    
    # Calculate feature importances
    feature_importances = dict(zip(feature_names, model.feature_importances_))
    
    # Display results
    print()
    print("=" * 60)
    print("✅ Training Complete!")
    print("=" * 60)
    print(f"📊 Training Accuracy: {train_score:.4f}")
    print(f"📊 Test Accuracy: {test_score:.4f}")
    print(f"🌳 Number of Trees: {n_estimators}")
    print(f"💾 Model saved to: {model_path}")
    print()
    print("📈 Feature Importances:")
    for feature, importance in feature_importances.items():
        print(f"  - {feature}: {importance:.4f}")
    print()
    print("=" * 60)
    print("The model is now ready for inference!")
    print("=" * 60)
    print()
    print("To start the agent:")
    print("  python src/agents/external_agent/agents/iris_classifier/main.py")


if __name__ == '__main__':
    main()


