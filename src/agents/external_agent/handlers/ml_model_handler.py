"""ML Model handler for external agents."""
import json
import pickle
from pathlib import Path
from typing import Any, Dict

import numpy as np

from src.agents.external_agent.base.base_handler import BaseHandler


class MLModelHandler(BaseHandler):
    """Handler for ML model inference.
    
    Supports:
    - scikit-learn models (pickle)
    - Model loading and inference
    - Input preprocessing
    - Output postprocessing
    """
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize ML Model handler.
        
        Args:
            config: Configuration dictionary with:
                - model_path: Path to model file
                - model_type: Type of model (sklearn, pytorch, tensorflow, onnx)
                - preprocess: Preprocessing mode (auto, custom, none)
        """
        super().__init__(config)
        self.model_path = Path(config.get('model_path', ''))
        self.model_type = config.get('model_type', 'sklearn')
        self.preprocess_mode = config.get('preprocess', 'auto')
        self.model: Any = None
        
        if not self.model_path or not self.model_path.exists():
            raise ValueError(f"Model file not found: {self.model_path}")
    
    async def initialize(self) -> None:
        """Load the ML model."""
        print(f"[DEBUG] Initializing MLModelHandler")
        print(f"[DEBUG] Model path: {self.model_path}")
        print(f"[DEBUG] Model type: {self.model_type}")
        
        try:
            if self.model_type == 'sklearn':
                # Load scikit-learn model
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
                print("[DEBUG] scikit-learn model loaded successfully")
            
            elif self.model_type == 'pytorch':
                # Load PyTorch model
                import torch
                self.model = torch.load(self.model_path, map_location='cpu')
                self.model.eval()
                print("[DEBUG] PyTorch model loaded successfully")
            
            elif self.model_type == 'tensorflow':
                # Load TensorFlow model
                import tensorflow as tf
                self.model = tf.keras.models.load_model(self.model_path)
                print("[DEBUG] TensorFlow model loaded successfully")
            
            elif self.model_type == 'onnx':
                # Load ONNX model
                import onnxruntime as ort
                self.model = ort.InferenceSession(str(self.model_path))
                print("[DEBUG] ONNX model loaded successfully")
            
            else:
                raise ValueError(f"Unsupported model type: {self.model_type}")
            
            self._set_initialized(True)
            print("[DEBUG] MLModelHandler initialized")
            
        except Exception as e:
            print(f"[DEBUG] ERROR: Failed to load model: {e}")
            raise
    
    def _preprocess_input(self, data: Any) -> Any:
        """Preprocess input data for model.
        
        Args:
            data: Input data (can be dict, list, or numpy array)
            
        Returns:
            Preprocessed data ready for model
        """
        if self.preprocess_mode == 'none':
            return data
        
        # Auto preprocessing
        if isinstance(data, dict):
            # Convert dict to array (assume values are features)
            values = list(data.values())
            return np.array(values).reshape(1, -1)
        
        elif isinstance(data, list):
            return np.array(data).reshape(1, -1)
        
        elif isinstance(data, str):
            # Try to parse JSON
            try:
                parsed = json.loads(data)
                if isinstance(parsed, dict):
                    return np.array(list(parsed.values())).reshape(1, -1)
                elif isinstance(parsed, list):
                    return np.array(parsed).reshape(1, -1)
            except:
                pass
        
        return data
    
    async def process(self, query: str) -> Dict[str, Any]:
        """Process query by running model inference.
        
        Args:
            query: Input query (JSON string or plain text)
            
        Returns:
            Prediction results as dictionary
        """
        if not self.model:
            raise RuntimeError("Model not loaded. Call initialize() first.")
        
        # Parse input
        try:
            data = json.loads(query)
        except json.JSONDecodeError:
            # Try space-separated values
            try:
                values = [float(x) for x in query.split()]
                data = values
            except:
                data = query
        
        # Preprocess
        processed_input = self._preprocess_input(data)
        
        print(f"[DEBUG] Running model inference")
        print(f"[DEBUG] Input shape: {processed_input.shape if hasattr(processed_input, 'shape') else 'N/A'}")
        
        try:
            # Run inference based on model type
            if self.model_type == 'sklearn':
                prediction = self.model.predict(processed_input)[0]
                
                # Try to get probabilities if available
                result = {'prediction': int(prediction) if isinstance(prediction, (int, np.integer)) else float(prediction)}
                
                if hasattr(self.model, 'predict_proba'):
                    probabilities = self.model.predict_proba(processed_input)[0]
                    result['probabilities'] = {
                        f'class_{i}': float(prob) for i, prob in enumerate(probabilities)
                    }
                    result['confidence'] = float(max(probabilities))
            
            elif self.model_type == 'pytorch':
                import torch
                with torch.no_grad():
                    if isinstance(processed_input, np.ndarray):
                        processed_input = torch.from_numpy(processed_input).float()
                    output = self.model(processed_input)
                    prediction = output.argmax(dim=1).item()
                    probabilities = torch.softmax(output, dim=1)[0].tolist()
                
                result = {
                    'prediction': int(prediction),
                    'probabilities': {f'class_{i}': float(prob) for i, prob in enumerate(probabilities)},
                    'confidence': float(max(probabilities))
                }
            
            elif self.model_type == 'tensorflow':
                output = self.model.predict(processed_input, verbose=0)
                prediction = int(np.argmax(output[0]))
                probabilities = output[0].tolist()
                
                result = {
                    'prediction': prediction,
                    'probabilities': {f'class_{i}': float(prob) for i, prob in enumerate(probabilities)},
                    'confidence': float(max(probabilities))
                }
            
            elif self.model_type == 'onnx':
                input_name = self.model.get_inputs()[0].name
                output = self.model.run(None, {input_name: processed_input.astype(np.float32)})[0]
                prediction = int(np.argmax(output[0]))
                probabilities = output[0].tolist()
                
                result = {
                    'prediction': prediction,
                    'probabilities': {f'class_{i}': float(prob) for i, prob in enumerate(probabilities)},
                    'confidence': float(max(probabilities))
                }
            
            else:
                raise ValueError(f"Unsupported model type: {self.model_type}")
            
            print(f"[DEBUG] Prediction: {result}")
            return result
            
        except Exception as e:
            print(f"[DEBUG] Inference error: {e}")
            raise Exception(f"Model inference failed: {str(e)}")
    
    async def cleanup(self) -> None:
        """Cleanup model resources."""
        # Most models don't need explicit cleanup, but PyTorch/TensorFlow might
        if self.model_type == 'pytorch' and self.model:
            import torch
            del self.model
            torch.cuda.empty_cache() if torch.cuda.is_available() else None
        
        self.model = None
        self._set_initialized(False)
        print("[DEBUG] MLModelHandler cleaned up")


