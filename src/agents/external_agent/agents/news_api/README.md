# NewsAPI Agent

A REST API agent that fetches the latest news articles from NewsAPI.org using the external agent framework. Returns top 5 articles from the last 7 days for any topic.

## Features

- 📰 Get latest news articles about any topic
- 📅 Automatically filters articles from the last 7 days
- 🔝 Returns top 5 most recent articles
- 🔄 Automatic topic extraction from natural language queries
- 📝 Formatted, readable output with article details

## Setup

### 1. Get API Key

1. Visit [NewsAPI.org](https://newsapi.org/register)
2. Sign up for a free account (100 requests/day free tier)
3. Get your API key from the dashboard
4. Add it to your `.env` file:

```bash
# Copy example file if you don't have .env
cp .env.example .env

# Edit .env and add your API key
NEWS_API_KEY=your-api-key-here
```

**Note:** The agent automatically loads environment variables from `.env` file.

### 2. Run the Agent

```bash
# Start the NewsAPI agent
python src/agents/external_agent/agents/news_api/main.py
```

The agent will start on port 10012.

### 3. Add to Orchestrator

Add the agent URL to `config/orchestrator.yaml`:

```yaml
remote_agent_urls:
  - "http://localhost:10002"  # Simple RAG Agent
  - "http://localhost:10004"  # Image Caption Agent
  - "http://localhost:10005"  # Iris Classifier Agent
  - "http://localhost:10012"  # NewsAPI Agent
```

## Usage

### Via Orchestrator

Ask the orchestrator news-related questions:

- "Latest news about Artificial Intelligence"
- "What is happening with technology?"
- "News about climate change"
- "Top news on machine learning"
- "Latest updates on space exploration"

### Direct API Testing

You can test the agent directly:

```bash
# Using curl
curl -X POST http://localhost:10012/.well-known/agent.json

# Or use the test script
python tests/test_news_api.py
```

## Input Formats

The agent accepts various input formats:

1. **Plain text queries:**
   - "Latest news about AI"
   - "What is happening with technology?"
   - "News about climate change"

2. **JSON format:**
   ```json
   {"q": "machine learning", "pageSize": 5}
   ```

3. **Simple topic:**
   - "Artificial Intelligence"
   - "Technology"

## Output Format

The agent returns formatted news articles including:

- Article title
- Source name
- Publication date and time
- Article description (truncated if long)
- Article URL

Example output:
```
📰 **Latest News**

Found 1234 articles. Showing top 5 from the last 7 days:

**1. AI Breakthrough in Medical Diagnosis**
   Source: Tech News Daily
   Published: January 15, 2025 at 10:30 AM
   Researchers have developed a new AI system that can...
   🔗 https://example.com/article1

**2. Climate Change Summit Results**
   Source: Environmental Times
   Published: January 14, 2025 at 02:15 PM
   World leaders gathered to discuss...
   🔗 https://example.com/article2

---
_Powered by NewsAPI.org_
```

## Configuration

The agent is configured in `config/agents/news_api.yaml`:

```yaml
agent:
  name: "NewsAPI Agent"
  port: 10012
  url: "http://localhost:10012"
  
  agent_config:
    agent_type: "rest_api"
    handler_config:
      api_url: "https://newsapi.org/v2/everything"
      method: "GET"
```

## Default Behavior

- **Time Range:** Last 7 days (automatically calculated)
- **Number of Articles:** Top 5 (most recent)
- **Sort Order:** By publication date (newest first)
- **Language:** English

## Troubleshooting

### API Key Not Working
- Verify your API key is in `.env` file: `grep NEWS_API_KEY .env`
- Check `.env` file exists in project root
- Verify API key is valid and not expired
- Review API rate limits (free tier: 100 requests/day)

### No Articles Found
- Try a different topic or search term
- Some topics may not have recent articles
- Check if the topic name is spelled correctly

### Agent Not Starting
- Check port 10012 is not already in use
- Verify configuration file exists: `config/agents/news_api.yaml`
- Check agent logs for specific errors

### Agent Not Discovered by Orchestrator
- Ensure agent is running and accessible
- Verify URL in orchestrator config matches agent URL exactly
- Restart orchestrator to discover new agents

## API Reference

This agent uses the [NewsAPI Everything endpoint](https://newsapi.org/docs/endpoints/everything).

**Endpoint:** `https://newsapi.org/v2/everything`

**Parameters:**
- `q`: Search query/topic (e.g., "Artificial Intelligence")
- `apiKey`: Your API key (from environment variable)
- `language`: Language code (default: "en")
- `sortBy`: Sort order (default: "publishedAt")
- `pageSize`: Number of articles (default: 5)
- `from`: Start date (automatically set to 7 days ago)

## License

This agent uses the NewsAPI.org API. Please review their [terms of service](https://newsapi.org/terms).

