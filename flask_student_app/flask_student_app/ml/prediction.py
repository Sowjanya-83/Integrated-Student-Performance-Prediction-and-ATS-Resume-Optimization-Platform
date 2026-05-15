"""
Logistic Regression for student Pass/Fail prediction.
Features: [normalized_percentage, normalized_attendance, normalized_behavior]
Label: 1 = Pass, 0 = Fail

Pure Python + NumPy — no sklearn required.
"""

import numpy as np


def sigmoid(z):
    return 1 / (1 + np.exp(-np.clip(z, -500, 500)))


def _generate_synthetic_data():
    samples = []

    # Pass/Fail should be determined by percentage only.
    # Attendance and behavior can influence confidence, but not the final pass/fail decision.
    for p in range(0, 101, 5):
        for a in range(0, 101, 10):
            for b in range(0, 101, 10):
                label = 1 if p >= 35 else 0
                samples.append((p, a, b, label))

    return samples


def train_model(real_samples=None, epochs=2000, lr=0.1):
    """
    Train logistic regression on synthetic + real data.
    real_samples: list of (percentage, attendance, behavior_score, label) tuples
    Returns (w0, w1, w2, bias)
    """
    synthetic = _generate_synthetic_data()
    all_samples = synthetic[:]

    if real_samples:
        # Real data weighted 3x
        all_samples += real_samples * 3

    data = np.array(all_samples, dtype=float)
    X = data[:, :3] / 100.0          # normalize to [0,1]
    y = data[:, 3]
    n = len(y)

    w = np.zeros(3)
    b = 0.0

    for _ in range(epochs):
        z = X @ w + b
        pred = sigmoid(z)
        err = pred - y
        w -= lr * (X.T @ err) / n
        b -= lr * err.mean()

    return w[0], w[1], w[2], b


def predict(percentage, attendance, behavior_score, model):
    """
    Predict result using trained model weights.
    model: (w0, w1, w2, bias)
    Returns dict with grade, result, probability, percentage, behavior_impact
    """
    w0, w1, w2, bias = model
    z = w0 * (percentage / 100) + w1 * (attendance / 100) + w2 * (behavior_score / 100) + bias
    prob = float(sigmoid(z))
    grade = _grade(percentage)
    result = "Pass" if percentage >= 35 else "Fail"
    return {
        "percentage": round(percentage, 2),
        "grade": grade,
        "result": result,
        "probability": round(prob, 4),
        "behavior_score": round(behavior_score, 2),
        "behavior_impact": round(w2 * (behavior_score / 100), 4),
    }


def _grade(pct):
    if pct >= 75:
        return "A"
    if pct >= 60:
        return "B"
    if pct >= 50:
        return "C"
    return "D"


def calculate_percentage(marks: dict) -> float:
    """Average of all subject marks."""
    values = list(marks.values())
    if not values:
        return 0.0
    return round(sum(values) / len(values), 2)
