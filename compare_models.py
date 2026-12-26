import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.ml.config import FEATURES, TARGET

data = pd.read_csv("dataset/sample_network_data.csv")
X_train, X_test, y_train, y_test = train_test_split(
    data[FEATURES], data[TARGET], test_size=0.2, random_state=42, stratify=data[TARGET])

models = {
    "Current Random Forest": RandomForestClassifier(150, random_state=42, class_weight="balanced"),
    "Tuned Random Forest": RandomForestClassifier(300, max_depth=5, min_samples_leaf=20,
                                                  random_state=42, class_weight="balanced"),
    "Logistic Regression": make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced")),
    "Gradient Boosting": HistGradientBoostingClassifier(max_depth=3, learning_rate=0.03,
                                                        class_weight="balanced", random_state=42),
}
folds = StratifiedKFold(5, shuffle=True, random_state=42)
print(f"Failures in test set: {y_test.sum()} of {len(y_test)}")
for name, model in models.items():
    # choose the threshold on training data only
    p = cross_val_predict(model, X_train, y_train, cv=folds, method="predict_proba")[:, 1]
    threshold = max(np.arange(0.1, 0.9, 0.01), key=lambda t: f1_score(y_train, p >= t))
    test_p = model.fit(X_train, y_train).predict_proba(X_test)[:, 1]
    pred = test_p >= threshold
    print(f"\n{name}: threshold {threshold:.2f}, recall {recall_score(y_test, pred):.0%}, "
          f"precision {precision_score(y_test, pred):.2f}, F1 {f1_score(y_test, pred):.0%}, "
          f"ROC AUC {roc_auc_score(y_test, test_p):.2f}, accuracy {(pred == y_test).mean():.0%}")
    print(confusion_matrix(y_test, pred))
