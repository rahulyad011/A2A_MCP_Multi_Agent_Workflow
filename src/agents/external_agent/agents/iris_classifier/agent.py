"""Iris Classifier Agent using external agent framework with custom transformations."""
import json
from typing import Any, Dict

from src.agents.external_agent.base.base_agent import BaseExternalAgent
from src.agents.external_agent.utils.agent_factory import AgentFactory
from src.utils.config_loader import ConfigLoader


class IrisClassifierAgent(BaseExternalAgent):
    """Iris Classifier Agent with custom input/output transformations.
    
    This agent extends BaseExternalAgent to add iris-specific:
    - Input parsing (JSON, list, space-separated formats)
    - Class name mapping (0->setosa, 1->versicolor, 2->virginica)
    - Custom output formatting
    """
    
    def __init__(self, config: Dict[str, Any], handler):
        """Initialize the Iris Classifier Agent.
        
        Args:
            config: Agent configuration dictionary
            handler: Handler instance (ML Model handler)
        """
        super().__init__(config, handler)
        self.class_names = ['setosa', 'versicolor', 'virginica']
        self.feature_names = ['sepal_length', 'sepal_width', 'petal_length', 'petal_width']
    
    def _custom_input_transform(self, query: str) -> Any:
        """Parse iris input in multiple formats.
        
        Supports:
        - JSON: {"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}
        - List: [5.1, 3.5, 1.4, 0.2]
        - Space-separated: "5.1 3.5 1.4 0.2"
        - Comma-separated: "5.1, 3.5, 1.4, 0.2"
        
        Args:
            query: Input query string
            
        Returns:
            Dictionary with feature names and values, or original query if parsing fails
        """
        query = query.strip()
        
        # Try JSON first
        try:
            data = json.loads(query)
            if isinstance(data, dict):
                # Extract features in correct order
                return {
                    'sepal_length': float(data.get('sepal_length', 0.0)),
                    'sepal_width': float(data.get('sepal_width', 0.0)),
                    'petal_length': float(data.get('petal_length', 0.0)),
                    'petal_width': float(data.get('petal_width', 0.0)),
                }
            elif isinstance(data, list):
                if len(data) == 4:
                    return {
                        'sepal_length': float(data[0]),
                        'sepal_width': float(data[1]),
                        'petal_length': float(data[2]),
                        'petal_width': float(data[3]),
                    }
        except (json.JSONDecodeError, (ValueError, KeyError, IndexError)):
            pass
        
        # Try space-separated or comma-separated
        try:
            values = query.replace(',', ' ').split()
            if len(values) == 4:
                return {
                    'sepal_length': float(values[0]),
                    'sepal_width': float(values[1]),
                    'petal_length': float(values[2]),
                    'petal_width': float(values[3]),
                }
        except (ValueError, IndexError):
            pass
        
        # Return original query if parsing fails
        return query
    
    def _custom_output_transform(self, response: Dict[str, Any]) -> str:
        """Format iris classification output with class names.
        
        Args:
            response: Handler response dictionary
            
        Returns:
            Formatted string for iris classification result
        """
        # Check for error
        if 'error' in response:
            if 'Model not trained' in response.get('error', ''):
                return (
                    "❌ **Model Not Trained**\n\n"
                    "The Iris Classifier model has not been trained yet.\n\n"
                    "To train the model, run:\n"
                    "```bash\n"
                    "python src/agents/external_agent/agents/iris_classifier/train.py\n"
                    "```\n\n"
                    "This will train the model offline and save it for inference."
                )
            return f"❌ **Error**\n\n{response['error']}\n"
        
        # Extract prediction and probabilities
        prediction = response.get('prediction', 0)
        probabilities = response.get('probabilities', {})
        confidence = response.get('confidence', 0.0)
        
        # Map prediction to class name
        if isinstance(prediction, int) and 0 <= prediction < len(self.class_names):
            predicted_class = self.class_names[prediction]
        else:
            predicted_class = f"class_{prediction}"
        
        # Map probabilities to class names
        class_probs = {}
        for key, prob in probabilities.items():
            # Handle both 'class_0' format and numeric keys
            if key.startswith('class_'):
                class_idx = int(key.split('_')[1])
                if 0 <= class_idx < len(self.class_names):
                    class_probs[self.class_names[class_idx]] = prob
            else:
                class_probs[key] = prob
        
        # Format response
        response_parts = [
            "🌺 **Iris Flower Classification Result**\n\n",
            "**Predicted Class:** {}\n".format(predicted_class.title()),
            "**Confidence:** {:.2%}\n\n".format(confidence),
            "**Class Probabilities:**\n",
        ]
        
        for class_name, prob in class_probs.items():
            response_parts.append("- {}: {:.2%}\n".format(class_name.title(), prob))
        
        response_parts.extend([
            "\n---\n",
            "_Generated using Random Forest Classifier_\n"
        ])
        
        return ''.join(response_parts)
    
    async def stream_response(self, query: str):
        """Stream response with custom input validation.
        
        Args:
            query: User query string
            
        Yields:
            Dict with 'content' and 'done' keys
        """
        # Transform input
        transformed_input = self._transform_input(query)
        
        # Validate input format
        if not isinstance(transformed_input, dict) or not all(
            key in transformed_input for key in self.feature_names
        ):
            error_msg = (
                "❌ **Invalid Input Format**\n\n"
                "Please provide 4 feature values in one of these formats:\n\n"
                "**JSON format:**\n"
                "```json\n"
                '{"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}\n'
                "```\n\n"
                "**List format:**\n"
                "```\n"
                "[5.1, 3.5, 1.4, 0.2]\n"
                "```\n\n"
                "**Space or comma-separated:**\n"
                "```\n"
                "5.1 3.5 1.4 0.2\n"
                "```\n\n"
                "**Feature names:**\n"
                "- sepal_length (cm)\n"
                "- sepal_width (cm)\n"
                "- petal_length (cm)\n"
                "- petal_width (cm)\n"
            )
            yield {'content': error_msg, 'done': False}
            yield {'content': '', 'done': True}
            return
        
        # Convert to list format for ML model handler
        handler_query = json.dumps([
            transformed_input['sepal_length'],
            transformed_input['sepal_width'],
            transformed_input['petal_length'],
            transformed_input['petal_width'],
        ])
        
        # Process with handler
        try:
            handler_response = await self.handler.process(handler_query)
            
            # Add input features to response for display
            handler_response['input_features'] = transformed_input
            
            # Transform output
            formatted_response = self._transform_output(handler_response)
            
            # Add input features to formatted response
            if isinstance(formatted_response, str) and 'Input Features' not in formatted_response:
                features_text = (
                    f"**Input Features:**\n"
                    f"- Sepal Length: {transformed_input['sepal_length']} cm\n"
                    f"- Sepal Width: {transformed_input['sepal_width']} cm\n"
                    f"- Petal Length: {transformed_input['petal_length']} cm\n"
                    f"- Petal Width: {transformed_input['petal_width']} cm\n\n"
                    "---\n\n"
                )
                formatted_response = features_text + formatted_response
            
            # Stream response
            yield {'content': formatted_response, 'done': False}
            yield {'content': '', 'done': True}
            
        except Exception as e:
            error_msg = (
                f"❌ **Error**\n\n"
                f"An error occurred while processing your request: {str(e)}\n\n"
                f"Please check the configuration and try again.\n"
            )
            yield {'content': error_msg, 'done': False}
            yield {'content': '', 'done': True}


def create_agent() -> IrisClassifierAgent:
    """Create an Iris Classifier agent instance from configuration.
    
    Returns:
        IrisClassifierAgent instance
    """
    # Load configuration
    config_loader = ConfigLoader()
    agent_config = config_loader.load_agent_config("iris_classifier")
    
    # Convert to dict format expected by factory
    config_dict = {
        'agent_config': agent_config.agent_config,
        'input_transformation': agent_config.agent_config.get('input_transformation', {}),
        'output_transformation': agent_config.agent_config.get('output_transformation', {}),
    }
    
    # Create handler using factory
    handler = AgentFactory.create_handler(
        agent_config.agent_config.get('agent_type', 'ml_model'),
        agent_config.agent_config.get('handler_config', {})
    )
    
    # Create custom agent with handler
    agent = IrisClassifierAgent(config_dict, handler)
    
    return agent


