"""NewsAPI agent using external agent framework with custom transformations."""
from datetime import datetime, timedelta
from typing import Any, Dict
import json
import re

from src.agents.external_agent.base.base_agent import BaseExternalAgent
from src.agents.external_agent.utils.agent_factory import AgentFactory
from src.utils.config_loader import ConfigLoader


class NewsAPIAgent(BaseExternalAgent):
    """NewsAPI Agent with custom input/output transformations.
    
    This agent extends BaseExternalAgent to add news-specific:
    - Input parsing (extract topic from text queries)
    - News article formatting
    - Error handling for API responses
    """
    
    def _custom_input_transform(self, query: str) -> Any:
        """Transform user query to API request format.
        
        Supports:
        - Plain text: "latest news about AI" -> {"q": "AI"}
        - JSON: {"q": "technology", "pageSize": 5}
        
        Args:
            query: User query string
            
        Returns:
            Dictionary with API query parameters
        """
        # Try to parse as JSON first
        try:
            data = json.loads(query.strip())
            if isinstance(data, dict):
                # Ensure required fields
                if 'q' not in data:
                    # Extract topic from other fields
                    data['q'] = data.get('topic', data.get('query', data.get('search', query)))
                # Set defaults if not specified
                if 'pageSize' not in data:
                    data['pageSize'] = 5
                if 'language' not in data:
                    data['language'] = 'en'
                if 'sortBy' not in data:
                    data['sortBy'] = 'publishedAt'
                # Calculate date 7 days ago
                if 'from' not in data:
                    seven_days_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
                    data['from'] = seven_days_ago
                # Add API key if not present
                if 'apiKey' not in data:
                    import os
                    api_key = os.getenv('NEWS_API_KEY')
                    if api_key:
                        data['apiKey'] = api_key
                return data
        except json.JSONDecodeError:
            pass
        
        # Plain text query - extract topic
        query_lower = query.lower().strip()
        
        # Remove common phrases
        remove_phrases = [
            'get', 'fetch', 'show', 'tell', 'me', 'the', 'latest', 'news', 'about', 'on',
            'what', 'is', 'current', 'recent', 'top', 'articles', 'headlines'
        ]
        
        words = query_lower.split()
        topic_words = [w for w in words if w not in remove_phrases]
        topic = ' '.join(topic_words) if topic_words else query
        
        # Clean up topic (remove extra words)
        topic = re.sub(r'\b(news|articles|headlines|latest|recent|top)\b', '', topic, flags=re.IGNORECASE).strip()
        
        # Calculate date 7 days ago
        seven_days_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        
        # Get API key from environment
        import os
        api_key = os.getenv('NEWS_API_KEY')
        
        # Build API request
        request_params = {
            'q': topic if topic else 'technology',  # Default topic
            'language': 'en',
            'sortBy': 'publishedAt',  # newest first
            'pageSize': 5,  # top 5 articles
            'from': seven_days_ago,  # last 7 days
        }
        
        # Add API key if available (NewsAPI uses 'apiKey' as parameter name)
        if api_key:
            request_params['apiKey'] = api_key
        
        return request_params
    
    def _custom_output_transform(self, response: Dict[str, Any]) -> str:
        """Format NewsAPI response as readable text.
        
        Args:
            response: API response dictionary
            
        Returns:
            Formatted string with news articles
        """
        # Check for errors
        if 'error' in response or 'message' in response:
            error_msg = response.get('error') or response.get('message', 'Unknown error')
            if 'API key' in str(error_msg) or 'Invalid API key' in str(error_msg):
                return (
                    f"❌ **API Key Error**\n\n"
                    f"{error_msg}\n\n"
                    f"**Solution:**\n"
                    f"1. Get a free API key from https://newsapi.org/register\n"
                    f"2. Add it to your .env file: `NEWS_API_KEY=your-key`\n"
                    f"3. Restart the agent\n"
                )
            return f"❌ **Error**\n\n{error_msg}\n"
        
        # Extract articles
        status = response.get('status', 'unknown')
        if status != 'ok':
            return f"❌ **API Error**\n\nStatus: {status}\n"
        
        total_results = response.get('totalResults', 0)
        articles = response.get('articles', [])
        
        if not articles:
            query = response.get('query', 'your search')
            return (
                f"📰 **No Articles Found**\n\n"
                f"No news articles found for: {query}\n"
                f"Try a different topic or check your search terms.\n"
            )
        
        # Format response
        result_parts = [
            f"📰 **Latest News**\n\n",
            f"Found {total_results} articles. Showing top {len(articles)} from the last 7 days:\n\n",
        ]
        
        for i, article in enumerate(articles, 1):
            title = article.get('title', 'No title')
            source = article.get('source', {}).get('name', 'Unknown source')
            published = article.get('publishedAt', '')
            url = article.get('url', '')
            description = article.get('description', '')
            
            # Format date
            if published:
                try:
                    # Parse ISO format: 2025-01-15T10:30:00Z
                    pub_date = datetime.fromisoformat(published.replace('Z', '+00:00'))
                    formatted_date = pub_date.strftime('%B %d, %Y at %I:%M %p')
                except:
                    formatted_date = published
            else:
                formatted_date = 'Unknown date'
            
            result_parts.extend([
                f"**{i}. {title}**\n",
                f"   Source: {source}\n",
                f"   Published: {formatted_date}\n",
            ])
            
            if description:
                # Truncate long descriptions
                desc = description[:200] + '...' if len(description) > 200 else description
                result_parts.append(f"   {desc}\n")
            
            if url:
                result_parts.append(f"   🔗 {url}\n")
            
            result_parts.append("\n")
        
        result_parts.extend([
            "---\n",
            "_Powered by NewsAPI.org_\n"
        ])
        
        return ''.join(result_parts)


def create_agent() -> NewsAPIAgent:
    """Create a NewsAPI agent instance from configuration.
    
    Returns:
        NewsAPIAgent instance
    """
    # Load configuration
    config_loader = ConfigLoader()
    agent_config = config_loader.load_agent_config("news_api")
    
    # Convert to dict format expected by factory
    config_dict = {
        'agent_config': agent_config.agent_config,
        'input_transformation': agent_config.agent_config.get('input_transformation', {}),
        'output_transformation': agent_config.agent_config.get('output_transformation', {}),
    }
    
    # Create handler using factory
    handler = AgentFactory.create_handler(
        agent_config.agent_config.get('agent_type', 'rest_api'),
        agent_config.agent_config.get('handler_config', {})
    )
    
    # Create custom agent with handler
    agent = NewsAPIAgent(config_dict, handler)
    
    return agent

