from pathlib import Path
from src.ml.data_generator import generate_dataset
from src.ml.train_model import train_model
from src.ml.evaluation import evaluate_model

def main():
    Path("dataset").mkdir(exist_ok=True)
    Path("models").mkdir(exist_ok=True)
    Path("reports").mkdir(exist_ok=True)
    data_path = Path("dataset/sample_network_data.csv")
    if not data_path.exists():
        generate_dataset(data_path)
    model, X_test, y_test = train_model(data_path)
    print(evaluate_model(model, X_test, y_test))
    print("\\nDay 1 AI foundation completed.")

if __name__ == "__main__":
    main()
