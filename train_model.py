from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import numpy as np
import joblib

rng = np.random.RandomState(42)
scores_dup = rng.normal(loc=96, scale=2, size=300)
scores_uniq = rng.normal(loc=60, scale=15, size=700)
X = np.concatenate([scores_dup, scores_uniq]).reshape(-1,1)
y = np.concatenate([np.ones(len(scores_dup)), np.zeros(len(scores_uniq))])

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
clf = RandomForestClassifier(n_estimators=100, random_state=42)
clf.fit(X_train, y_train)

pred = clf.predict(X_test)
print(classification_report(y_test, pred))

joblib.dump(clf, 'model.pkl')
print('Saved model.pkl')
