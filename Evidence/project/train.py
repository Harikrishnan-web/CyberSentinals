"""Fit and compare all three detectors on a shared untouched test set."""
import json
import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from prepare import FIELDS, ROOT

def main():
    data = pd.read_csv(ROOT / "data/traffic.csv")
    train = data[data.split == "train"]
    test = data[data.split == "test"]
    models = {
        "Logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=1500, random_state=42)),
        "Random forest": RandomForestClassifier(n_estimators=32, max_depth=8, random_state=42),
        "Isolation Forest": IsolationForest(n_estimators=32, max_samples=128, contamination=0.05, random_state=42),
    }
    scores = []
    for name, model in models.items():
        if name == "Isolation Forest":
            model.fit(train.loc[train.family == "normal", FIELDS])
            pred = model.predict(test[FIELDS]) == -1
        else:
            model.fit(train[FIELDS], train.family != "normal")
            pred = model.predict(test[FIELDS])
        truth = test.family != "normal"
        tn, fp, fn, tp = confusion_matrix(truth, pred, labels=[False, True]).ravel()
        scores.append(dict(model=name, precision=round(precision_score(truth,pred),4), recall=round(recall_score(truth,pred),4),
                           tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp), unseen_recall=round(float(np.mean(pred[test.family == "portsweep"])),4)))
    (ROOT / "models").mkdir(exist_ok=True)
    (ROOT / "results").mkdir(exist_ok=True)
    joblib.dump(models, ROOT / "models/detectors.joblib", compress=3)
    report = dict(seed=42, sklearn=sklearn.__version__, train=len(train), test=len(test), unseen=int(sum(test.family=="portsweep")), scores=scores)
    (ROOT / "results/metrics.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report,indent=2))

if __name__ == "__main__":
    main()
