# import pickle
# import numpy as np
# from tensorflow.keras.models import load_model
# import logging
# import os

# logger = logging.getLogger(__name__)

# class MLModelManager:
#     """Manages ML model loading and predictions"""
    
#     def __init__(self, model_path, scaler_path, encoders_path):
#         self.model = None
#         self.scaler = None
#         self.label_encoders = None
#         self.model_loaded = False
#         self.classes = ['BENIGN', 'DDoS', 'DoS Hulk', 'PortScan']
        
#         self.load_model(model_path, scaler_path, encoders_path)
    
#     def load_model(self, model_path, scaler_path, encoders_path):
#         """Load pre-trained model, scaler, and label encoders"""
#         try:
#             if not os.path.exists(model_path):
#                 logger.warning(f"Model file not found: {model_path}. Running in demo mode.")
#                 return
            
#             self.model = load_model(model_path)
            
#             with open(scaler_path, 'rb') as f:
#                 self.scaler = pickle.load(f)
            
#             with open(encoders_path, 'rb') as f:
#                 self.label_encoders = pickle.load(f)
            
#             self.model_loaded = True
#             logger.info("ML model loaded successfully")
#         except Exception as e:
#             logger.error(f"Error loading model: {e}")
    
#     def preprocess_traffic(self, traffic_dict):
#         """Preprocess traffic data for model prediction"""
#         try:
#             # Extract features in order (adjust based on your model)
#             features = np.array([[
#                 traffic_dict.get('dst_port', 0),
#                 traffic_dict.get('protocol_encoded', 0),
#                 traffic_dict.get('flow_duration', 0),
#                 traffic_dict.get('total_fwd_packets', 0),
#                 traffic_dict.get('total_bwd_packets', 0),
#                 traffic_dict.get('fwd_packet_length_max', 0),
#                 traffic_dict.get('fwd_packet_length_min', 0),
#                 traffic_dict.get('fwd_packet_length_mean', 0),
#             ]])
            
#             if self.scaler is not None:
#                 features = self.scaler.transform(features)
            
#             return features
#         except Exception as e:
#             logger.error(f"Error preprocessing traffic: {e}")
#             return None
    
#     def predict(self, traffic_dict):
#         """Predict traffic class"""
#         try:
#             features = self.preprocess_traffic(traffic_dict)
#             if features is None:
#                 return 'UNKNOWN', 0.0
            
#             if self.model_loaded and self.model:
#                 prediction = self.model.predict(features, verbose=0)
#                 predicted_class_idx = np.argmax(prediction)
#                 confidence = float(np.max(prediction))
#                 predicted_label = self.classes[predicted_class_idx]
#             else:
#                 # Demo mode - random prediction
#                 predicted_label = np.random.choice(self.classes)
#                 confidence = np.random.uniform(0.7, 0.99)
            
#             return predicted_label, confidence
#         except Exception as e:
#             logger.error(f"Error predicting traffic: {e}")
#             return 'UNKNOWN', 0.0
    
#     def get_status(self):
#         """Get model status"""
#         return {
#             'model_loaded': self.model_loaded,
#             'model_path': 'loaded' if self.model_loaded else 'not_found',
#             'classes': self.classes,
#             'mode': 'production' if self.model_loaded else 'demo'
#         }


#================================end of v1=======================



# import pickle
# import numpy as np
# from tensorflow.keras.models import load_model
# from sklearn.preprocessing import StandardScaler
# import logging
# import os

# logger = logging.getLogger(__name__)


# def build_scaler_from_unknown(obj):
#     """Convert any scaler-like object into a StandardScaler with .transform()."""

#     # Case 1 — already a transformer
#     if hasattr(obj, "transform"):
#         return obj

#     # Case 2 — dict { mean, scale }
#     if isinstance(obj, dict):
#         mean = obj.get("mean") or obj.get("mu")
#         scale = obj.get("scale") or obj.get("std")
#         if mean is not None and scale is not None:
#             ss = StandardScaler()
#             mean, scale = np.asarray(mean), np.asarray(scale)
#             ss.mean_, ss.scale_ = mean, scale
#             ss.var_ = scale ** 2
#             ss.n_features_in_ = mean.shape[0]
#             logger.info("Loaded scaler from dict(mean, scale)")
#             return ss

#     # Case 3 — tuple/list (mean, scale)
#     if isinstance(obj, (tuple, list)) and len(obj) == 2:
#         mean, scale = map(np.asarray, obj)
#         ss = StandardScaler()
#         ss.mean_, ss.scale_ = mean, scale
#         ss.var_ = scale ** 2
#         ss.n_features_in_ = mean.shape[0]
#         logger.info("Loaded scaler from tuple(mean, scale)")
#         return ss

#     # Case 4 — numpy array of shape (2, n_features)
#     if isinstance(obj, np.ndarray):
#         if obj.ndim == 2 and obj.shape[0] == 2:
#             mean, scale = obj[0], obj[1]
#             ss = StandardScaler()
#             ss.mean_, ss.scale_ = mean, scale
#             ss.var_ = scale ** 2
#             ss.n_features_in_ = mean.shape[0]
#             logger.info("Loaded scaler from numpy array (mean & scale)")
#             return ss

#         logger.warning("Scaler is 1D numpy array — not enough data for scaling.")
#         return None

#     logger.error(f"Unsupported scaler type: {type(obj)}")
#     return None


# class MLModelManager:
#     """Manages ML model loading and predictions"""
    
#     def __init__(self, model_path, scaler_path, encoders_path):
#         self.model = None
#         self.scaler = None
#         self.label_encoders = None
#         self.model_loaded = False
#         self.classes = ['BENIGN', 'DDoS', 'DoS Hulk', 'PortScan']
        
#         self.load_model(model_path, scaler_path, encoders_path)
    
#     def load_model(self, model_path, scaler_path, encoders_path):
#         """Load model, scaler & encoders safely"""
#         try:
#             if not os.path.exists(model_path):
#                 logger.warning(f"Model file not found: {model_path}. Running in demo mode.")
#                 return
            
#             # Load model
#             self.model = load_model(model_path)

#             # Load scaler SAFELY
#             with open(scaler_path, 'rb') as f:
#                 raw_scaler = pickle.load(f)

#             self.scaler = build_scaler_from_unknown(raw_scaler)
#             if self.scaler is None:
#                 logger.warning("Scaler could not be interpreted — using fallback normalization.")
            
#             # Load encoders
#             with open(encoders_path, 'rb') as f:
#                 self.label_encoders = pickle.load(f)
            
#             self.model_loaded = True
#             logger.info("ML model loaded successfully")

#         except Exception as e:
#             logger.error(f"Error loading model: {e}")
    
#     def preprocess_traffic(self, traffic_dict):
#         """Preprocess traffic data for model prediction"""
#         try:
#             features = np.array([[
#                 traffic_dict.get('dst_port', 0),
#                 traffic_dict.get('protocol_encoded', 0),
#                 traffic_dict.get('flow_duration', 0),
#                 traffic_dict.get('total_fwd_packets', 0),
#                 traffic_dict.get('total_bwd_packets', 0),
#                 traffic_dict.get('fwd_packet_length_max', 0),
#                 traffic_dict.get('fwd_packet_length_min', 0),
#                 traffic_dict.get('fwd_packet_length_mean', 0),
#             ]])

#             # If scaler works → use it
#             if self.scaler is not None and hasattr(self.scaler, "transform"):
#                 return self.scaler.transform(features)

#             # Fallback — Min-Max normalize to keep prediction stable
#             logger.warning("Using fallback min-max normalization (no scaler).")
#             min_vals = features.min(axis=0, keepdims=True)
#             max_vals = features.max(axis=0, keepdims=True)
#             denom = (max_vals - min_vals)
#             denom[denom == 0] = 1
#             return (features - min_vals) / denom

#         except Exception as e:
#             logger.error(f"Error preprocessing traffic: {e}")
#             return None
    
#     def predict(self, traffic_dict):
#         """Predict traffic class"""
#         try:
#             features = self.preprocess_traffic(traffic_dict)
#             if features is None:
#                 return 'UNKNOWN', 0.0
            
#             if self.model_loaded and self.model:
#                 prediction = self.model.predict(features, verbose=0)
#                 idx = np.argmax(prediction)
#                 return self.classes[idx], float(np.max(prediction))
            
#             # Demo mode → random output
#             return np.random.choice(self.classes), float(np.random.uniform(0.7, 0.99))

#         except Exception as e:
#             logger.error(f"Error predicting traffic: {e}")
#             return 'UNKNOWN', 0.0
    
#     def get_status(self):
#         return {
#             'model_loaded': self.model_loaded,
#             'classes': self.classes,
#             'mode': 'production' if self.model_loaded else 'demo'
#         }

#======================================end of v2============================================

import pickle
import numpy as np
from tensorflow.keras.models import load_model
import logging
import os

logger = logging.getLogger(__name__)

class MLModelManager:
    """Manages ML model loading and predictions for IDS"""

    def __init__(self, model_path, scaler_path, encoders_path):
        self.model = None
        self.scaler = None
        self.label_encoders = None
        self.model_loaded = False
        self.classes = ['BENIGN', 'DDoS', 'DoS Hulk', 'PortScan']

        self.feature_order = []  # to store trained feature column order
        self.load_model(model_path, scaler_path, encoders_path)

    def load_model(self, model_path, scaler_path, encoders_path):
        """Load pre-trained model, scaler, and label encoders"""
        try:
            if not os.path.exists(model_path):
                logger.warning(f"Model file not found: {model_path}. Running in demo mode.")
                return

            # Load FNN model
            self.model = load_model(model_path)

            # Load scaler
            if os.path.exists(scaler_path):
                with open(scaler_path, 'rb') as f:
                    self.scaler = pickle.load(f)
            else:
                logger.warning(f"Scaler file not found: {scaler_path}")

            # Load label encoders
            if os.path.exists(encoders_path):
                with open(encoders_path, 'rb') as f:
                    self.label_encoders = pickle.load(f)
            else:
                logger.warning(f"Label encoders file not found: {encoders_path}")

            # Store feature order
            if self.label_encoders is not None:
                self.feature_order = list(self.label_encoders.keys())

            self.model_loaded = True
            logger.info("ML model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading model: {e}")

    def preprocess_traffic(self, traffic_dict):
        """Preprocess traffic dict to match trained model features"""
        try:
            if not self.feature_order:
                # Fallback for demo mode
                return np.zeros((1, 78), dtype=np.float32)

            features = []
            for col in self.feature_order:
                val = traffic_dict.get(col, 0)
                # Apply label encoding if needed
                if self.label_encoders and col in self.label_encoders:
                    le = self.label_encoders[col]
                    if isinstance(val, str):
                        try:
                            val = le.transform([val])[0]
                        except Exception:
                            val = 0
                features.append(val)

            features = np.array(features).reshape(1, -1)

            # Apply scaler
            if self.scaler:
                features = self.scaler.transform(features)

            return features
        except Exception as e:
            logger.error(f"Error preprocessing traffic: {e}")
            return None

    def predict(self, traffic_dict):
        """Predict traffic class"""
        try:
            features = self.preprocess_traffic(traffic_dict)
            if features is None:
                return 'UNKNOWN', 0.0

            if self.model_loaded and self.model:
                prediction = self.model.predict(features, verbose=0)
                predicted_class_idx = int(np.argmax(prediction))
                confidence = float(np.max(prediction))
                predicted_label = self.classes[predicted_class_idx]
            else:
                # Demo mode - random prediction
                predicted_label = np.random.choice(self.classes)
                confidence = np.random.uniform(0.7, 0.99)

            return predicted_label, confidence
        except Exception as e:
            logger.error(f"Error predicting traffic: {e}")
            return 'UNKNOWN', 0.0

    def get_status(self):
        """Get model status"""
        return {
            'model_loaded': self.model_loaded,
            'model_path': 'loaded' if self.model_loaded else 'not_found',
            'classes': self.classes,
            'mode': 'production' if self.model_loaded else 'demo'
        }
