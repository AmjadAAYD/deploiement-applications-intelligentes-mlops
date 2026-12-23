import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score

# Load the transactions: fraude is the answer to predict.
df = pd.read_csv("data/transactions.csv")
X = df.drop(columns="fraude")
y = df["fraude"]

# Use 75% for training and 25% for testing.
# Seed 42 makes the split reproducible.
Xtr, Xte, ytr, yte = train_test_split(
    X, y, test_size=0.25, random_state=42
)

# Train the reference model on the training data only.
model = LogisticRegression(max_iter=1000)
model.fit(Xtr, ytr)

# Evaluate fraud detection on transactions not used for training.
predictions = model.predict(Xte)
print("reference F1 =", round(f1_score(yte, predictions), 4))
