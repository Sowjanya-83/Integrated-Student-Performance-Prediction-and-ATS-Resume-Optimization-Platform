"""
Advanced ML Model to predict final exam marks based on internal assessments.
Uses Linear Regression to predict final marks from 1st and 2nd internal marks.

Features: [1st_internal_average, 2nd_internal_average, improvement_trend]
Target: Final exam marks (0-100)
"""

import numpy as np
from typing import Dict, List, Tuple


class MarksPredictor:
    """Predicts final exam marks based on internal assessments."""
    
    def __init__(self):
        self.weights = None
        self.bias = None
        self.is_trained = False
        self.subject_models = {}  # Store per-subject models
        self.all_subjects = set()  # Track all subjects seen during training
    
    def extract_subject_internal_marks(self, marks_dict: Dict) -> Dict[str, Tuple[float, float]]:
        """
        Extract 1st and 2nd internal marks for each subject.
        Returns: {subject: (1st_internal, 2nd_internal)}
        """
        subject_internals = {}
        
        for key, value in marks_dict.items():
            if isinstance(value, (int, float)):
                if key.startswith("1st_Internal_"):
                    subject = key.replace("1st_Internal_", "")
                    if subject not in subject_internals:
                        subject_internals[subject] = [0, 0]
                    subject_internals[subject][0] = value
                elif key.startswith("2nd_Internal_"):
                    subject = key.replace("2nd_Internal_", "")
                    if subject not in subject_internals:
                        subject_internals[subject] = [0, 0]
                    subject_internals[subject][1] = value
        
        return subject_internals
    
    def extract_subject_final_marks(self, marks_dict: Dict, subjects: List[str]) -> Dict[str, float]:
        """
        Extract final exam marks for subjects.
        Returns: {subject: final_mark}
        """
        final_marks = {}
        for subject in subjects:
            if subject in marks_dict and isinstance(marks_dict[subject], (int, float)):
                final_marks[subject] = marks_dict[subject]
        return final_marks
    
    def extract_internal_marks(self, marks_dict: Dict) -> Tuple[float, List[str]]:
        """
        Extract 1st and 2nd internal marks averages and subject list.
        Returns: (first_internal_avg, second_internal_avg, subjects_list)
        """
        subject_internals = self.extract_subject_internal_marks(marks_dict)
        
        if not subject_internals:
            return 0.0, 0.0, []
        
        first_totals = []
        second_totals = []
        subjects = []
        
        for subject, (first_int, second_int) in subject_internals.items():
            if first_int > 0 and second_int > 0:
                first_totals.append(first_int)
                second_totals.append(second_int)
                subjects.append(subject)
        
        if not first_totals:
            return 0.0, 0.0, []
        
        first_avg = sum(first_totals) / len(first_totals)
        second_avg = sum(second_totals) / len(second_totals)
        
        return first_avg, second_avg, subjects
    
    def build_training_data(self, students_list) -> Tuple[np.ndarray, np.ndarray]:
        """
        Build training dataset from students.
        X: [1st_internal_avg, 2nd_internal_avg, improvement_trend]
        y: final_exam_average
        """
        X_data = []
        y_data = []
        
        for student in students_list:
            try:
                marks = student.marks if hasattr(student, 'marks') else {}
                if not marks:
                    continue
                
                first_avg, second_avg, subjects = self.extract_internal_marks(marks)
                final_marks = self.extract_subject_final_marks(marks, subjects)
                
                if not final_marks or not subjects:
                    continue
                
                final_avg = sum(final_marks.values()) / len(final_marks)
                
                # Calculate improvement trend (2nd internal vs 1st internal)
                improvement = second_avg - first_avg if first_avg > 0 else 0
                
                X_data.append([first_avg, second_avg, improvement])
                y_data.append(final_avg)
            except Exception as e:
                continue
        
        return np.array(X_data, dtype=float), np.array(y_data, dtype=float)
    
    def train(self, students_list, epochs=1000, learning_rate=0.01):
        """
        Train linear regression model on student data.
        """
        X, y = self.build_training_data(students_list)
        
        if len(X) < 10:
            print(f"Warning: Only {len(X)} training samples. Model may be inaccurate.")
        
        # Normalize features to 0-100 scale
        X_normalized = X.copy()
        
        # Standardize X for better numerical stability
        X_mean = np.mean(X_normalized, axis=0)
        X_std = np.std(X_normalized, axis=0) + 1e-8
        X_normalized = (X_normalized - X_mean) / X_std
        
        # Standardize y
        y_mean = np.mean(y)
        y_std = np.std(y) + 1e-8
        y_normalized = (y - y_mean) / y_std
        
        # Initialize weights
        n_features = X.shape[1]
        self.weights = np.random.randn(n_features) * 0.01
        self.bias = 0.0
        
        # Store standardization parameters
        self.X_mean = X_mean
        self.X_std = X_std
        self.y_mean = y_mean
        self.y_std = y_std
        
        # Training loop with gradient clipping
        n_samples = len(y_normalized)
        for epoch in range(epochs):
            # Forward pass
            y_pred = X_normalized @ self.weights + self.bias
            
            # Calculate loss (MSE)
            error = y_pred - y_normalized
            loss = np.mean(error ** 2)
            
            # Backward pass with gradient clipping
            dw = (2 / n_samples) * (X_normalized.T @ error)
            dw = np.clip(dw, -1, 1)  # Clip gradients
            
            db = (2 / n_samples) * np.sum(error)
            db = np.clip(db, -1, 1)
            
            # Update weights with adaptive learning rate
            self.weights -= (learning_rate * dw)
            self.bias -= (learning_rate * db)
            
            # Early stopping if loss explodes
            if np.isnan(loss) or np.isinf(loss):
                break
        
        self.is_trained = True
        return loss if not (np.isnan(loss) or np.isinf(loss)) else 0.0
    
    def train_subject_models(self, students_list, epochs=500, learning_rate=0.01):
        """
        Train separate models for each subject.
        """
        # Collect all subjects and their data
        subject_data = {}  # {subject: [(first_internal, second_internal, final_mark)]}
        
        for student in students_list:
            try:
                marks = student.marks if hasattr(student, 'marks') else {}
                if not marks:
                    continue
                
                subject_internals = self.extract_subject_internal_marks(marks)
                subject_finals = self.extract_subject_final_marks(marks, list(subject_internals.keys()))
                
                for subject, (first_int, second_int) in subject_internals.items():
                    if subject in subject_finals and first_int > 0 and second_int > 0:
                        if subject not in subject_data:
                            subject_data[subject] = []
                        subject_data[subject].append((first_int, second_int, subject_finals[subject]))
            except Exception as e:
                continue
        
        # Train model for each subject
        for subject, data in subject_data.items():
            if len(data) < 5:  # Need minimum data
                continue
                
            # Prepare training data
            X = np.array([[d[0], d[1], d[1] - d[0]] for d in data])  # [1st, 2nd, improvement]
            y = np.array([d[2] for d in data])  # final marks
            
            # Standardize
            X_mean = np.mean(X, axis=0)
            X_std = np.std(X, axis=0) + 1e-8
            X_norm = (X - X_mean) / X_std
            
            y_mean = np.mean(y)
            y_std = np.std(y) + 1e-8
            y_norm = (y - y_mean) / y_std
            
            # Train linear regression
            weights = np.random.randn(3) * 0.01
            bias = 0.0
            
            for _ in range(epochs):
                y_pred = X_norm @ weights + bias
                error = y_pred - y_norm
                loss = np.mean(error ** 2)
                
                dw = (2 / len(y_norm)) * (X_norm.T @ error)
                dw = np.clip(dw, -1, 1)
                db = (2 / len(y_norm)) * np.sum(error)
                db = np.clip(db, -1, 1)
                
                weights -= learning_rate * dw
                bias -= learning_rate * db
                
                if np.isnan(loss) or np.isinf(loss):
                    break
            
            # Store model
            self.subject_models[subject] = {
                'weights': weights,
                'bias': bias,
                'X_mean': X_mean,
                'X_std': X_std,
                'y_mean': y_mean,
                'y_std': y_std,
                'training_samples': len(data)
            }
            
            self.all_subjects.add(subject)
        
        print(f"Trained subject models for {len(self.subject_models)} subjects")
        return len(self.subject_models)
    
    def predict_final_marks(self, first_internal_avg: float, second_internal_avg: float) -> Dict:
        """
        Predict final exam marks based on internal assessments.
        Returns: {
            'predicted_marks': predicted_final_avg (0-100),
            'confidence': confidence_score (0-1),
            'trend': 'improving' | 'stable' | 'declining',
            'recommendation': advisory text
        }
        """
        if not self.is_trained:
            return self._default_prediction(first_internal_avg, second_internal_avg)
        
        # Calculate improvement trend
        improvement = second_internal_avg - first_internal_avg
        
        # Prepare input
        X_input = np.array([[first_internal_avg, second_internal_avg, improvement]])
        
        # Normalize using training parameters
        X_normalized = (X_input - self.X_mean) / self.X_std
        
        # Predict on normalized scale
        y_pred_normalized = float(X_normalized @ self.weights + self.bias)
        
        # Denormalize
        predicted_final = y_pred_normalized * self.y_std + self.y_mean
        
        # Clamp to valid range (0-100)
        predicted_final = max(0, min(100, predicted_final))
        
        # Calculate confidence based on internal averages
        avg_internal = (first_internal_avg + second_internal_avg) / 2
        base_confidence = 0.75 + (avg_internal / 200)  # Higher internals = higher confidence
        
        if improvement > 3:
            trend = "improving"
            confidence = base_confidence + 0.1
        elif improvement < -3:
            trend = "declining"
            confidence = base_confidence - 0.05
        else:
            trend = "stable"
            confidence = base_confidence
        
        confidence = max(0.5, min(1.0, confidence))
        
        # Generate recommendation
        if trend == "improving":
            rec = f"📈 Strong improvement trend! Keep maintaining momentum."
        elif trend == "declining":
            rec = f"📉 Performance declining. Focus on weak areas."
        else:
            rec = f"📊 Performance is stable. Continue consistent efforts."
        
        return {
            "predicted_marks": round(predicted_final, 2),
            "first_internal": round(first_internal_avg, 2),
            "second_internal": round(second_internal_avg, 2),
            "improvement": round(improvement, 2),
            "confidence": round(confidence, 3),
            "trend": trend,
            "recommendation": rec,
            "potential_range": {
                "min": round(max(0, predicted_final - 8), 2),
                "max": round(min(100, predicted_final + 8), 2)
            }
        }
    
    def predict_subject_marks(self, student_marks: Dict) -> Dict[str, Dict]:
        """
        Predict final marks for each subject based on their internal assessments.
        Returns: {subject: prediction_dict}
        """
        subject_internals = self.extract_subject_internal_marks(student_marks)
        subject_predictions = {}
        
        for subject, (first_int, second_int) in subject_internals.items():
            if subject in self.subject_models and first_int > 0 and second_int > 0:
                model = self.subject_models[subject]
                
                # Prepare input
                improvement = second_int - first_int
                X_input = np.array([[first_int, second_int, improvement]])
                X_norm = (X_input - model['X_mean']) / model['X_std']
                
                # Predict
                y_pred_norm = float(X_norm @ model['weights'] + model['bias'])
                predicted_final = y_pred_norm * model['y_std'] + model['y_mean']
                predicted_final = max(0, min(100, predicted_final))
                
                # Calculate confidence and trend
                avg_internal = (first_int + second_int) / 2
                base_confidence = 0.75 + (avg_internal / 200)
                
                if improvement > 3:
                    trend = "improving"
                    confidence = base_confidence + 0.1
                elif improvement < -3:
                    trend = "declining"
                    confidence = base_confidence - 0.05
                else:
                    trend = "stable"
                    confidence = base_confidence
                
                confidence = max(0.5, min(1.0, confidence))
                
                # Generate recommendation
                if trend == "improving":
                    rec = f"📈 Strong improvement in {subject}!"
                elif trend == "declining":
                    rec = f"📉 Performance declining in {subject}."
                else:
                    rec = f"📊 {subject} performance is stable."
                
                subject_predictions[subject] = {
                    "predicted_marks": round(predicted_final, 2),
                    "first_internal": round(first_int, 2),
                    "second_internal": round(second_int, 2),
                    "improvement": round(improvement, 2),
                    "confidence": round(confidence, 3),
                    "trend": trend,
                    "recommendation": rec,
                    "potential_range": {
                        "min": round(max(0, predicted_final - 8), 2),
                        "max": round(min(100, predicted_final + 8), 2)
                    }
                }
            else:
                # Default prediction for subjects without trained models
                improvement = second_int - first_int
                predicted = (first_int * 0.3 + second_int * 0.4) + 20
                predicted = max(0, min(100, predicted))
                
                if improvement > 3:
                    trend = "improving"
                elif improvement < -3:
                    trend = "declining"
                else:
                    trend = "stable"
                
                subject_predictions[subject] = {
                    "predicted_marks": round(predicted, 2),
                    "first_internal": round(first_int, 2),
                    "second_internal": round(second_int, 2),
                    "improvement": round(improvement, 2),
                    "confidence": 0.65,
                    "trend": trend,
                    "recommendation": f"📊 {subject} prediction (limited data).",
                    "potential_range": {
                        "min": round(max(0, predicted - 15), 2),
                        "max": round(min(100, predicted + 15), 2)
                    }
                }
        
        return subject_predictions
    
    def _default_prediction(self, first_internal_avg: float, second_internal_avg: float) -> Dict:
        """
        Default prediction when model is not trained.
        Uses weighted average of internals as estimate.
        """
        # Weighted average: 1st internal = 30%, 2nd internal = 40%, potential = 30%
        predicted = (first_internal_avg * 0.3 + second_internal_avg * 0.4) + 20
        predicted = max(0, min(100, predicted))
        
        improvement = second_internal_avg - first_internal_avg
        if improvement > 3:
            trend = "improving"
        elif improvement < -3:
            trend = "declining"
        else:
            trend = "stable"
        
        return {
            "predicted_marks": round(predicted, 2),
            "first_internal": round(first_internal_avg, 2),
            "second_internal": round(second_internal_avg, 2),
            "improvement": round(improvement, 2),
            "confidence": 0.65,  # Lower confidence for default
            "trend": trend,
            "recommendation": "Model is warming up. Data collection in progress.",
            "potential_range": {
                "min": round(max(0, predicted - 15), 2),
                "max": round(min(100, predicted + 15), 2)
            }
        }
    
# Global predictor instance
marks_predictor = MarksPredictor()
