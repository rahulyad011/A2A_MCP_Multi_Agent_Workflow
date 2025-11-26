"""Test script for NewsAPI agent."""
import asyncio
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Load .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

import httpx


async def test_news_agent():
    """Test the NewsAPI agent."""
    agent_url = "http://localhost:10012"
    orchestrator_url = "http://localhost:10003"
    
    print("=" * 60)
    print("NewsAPI Agent - Test Script")
    print("=" * 60)
    print()
    
    # Check for API key
    api_key = os.getenv('NEWS_API_KEY')
    if not api_key:
        print("⚠️  WARNING: NEWS_API_KEY not set!")
        print("   Get a free API key from: https://newsapi.org/register")
        print("   Add it to your .env file:")
        print("     1. Copy .env.example to .env: cp .env.example .env")
        print("     2. Edit .env and add: NEWS_API_KEY=your-key-here")
        print()
        print("   The agent will still start but API calls may fail.")
        print()
    else:
        print(f"✓ API key found: {api_key[:10]}...")
        print()
    
    # Check if agent is running
    print("Checking if agent is running...")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{agent_url}/.well-known/agent.json")
            if response.status_code == 200:
                agent_info = response.json()
                print(f"✓ Agent is running: {agent_info.get('name', 'Unknown')}")
                print(f"  URL: {agent_info.get('url', agent_url)}")
                print()
            else:
                print(f"✗ Agent returned status {response.status_code}")
                return
    except Exception as e:
        print(f"✗ Cannot connect to agent: {e}")
        print(f"  Make sure the agent is running on {agent_url}")
        print()
        print("  Start the agent with:")
        print("    python src/agents/external_agent/agents/news_api/main.py")
        return
    
    # Test queries
    test_queries = [
        "Latest news about Artificial Intelligence",
        "What is happening with technology?",
        "News about climate change",
        "Top news on machine learning",
    ]
    
    print("=" * 60)
    print("Testing News Queries")
    print("=" * 60)
    print()
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        for i, query in enumerate(test_queries, 1):
            print(f"Test {i}/{len(test_queries)}: {query}")
            print("-" * 60)
            
            try:
                # Check agent card for available skills
                agent_card_response = await client.get(f"{agent_url}/.well-known/agent.json")
                if agent_card_response.status_code == 200:
                    print(f"✓ Agent is accessible")
                    print(f"  Query: {query}")
                    print(f"  Note: Full testing requires A2A protocol integration")
                    print(f"  Test via orchestrator or Streamlit app for complete functionality")
                else:
                    print(f"✗ Agent card not accessible")
                    
            except Exception as e:
                print(f"✗ Error: {e}")
            
            print()
    
    print("=" * 60)
    print("Test Complete")
    print("=" * 60)
    print()
    print("💡 To test the full functionality:")
    print("   1. Start the orchestrator: python src/agents/orchestrator/main_host.py")
    print("   2. Start Streamlit: streamlit run app.py")
    print("   3. Ask news questions via the UI")
    print()
    print("   Example queries:")
    print("   - 'Latest news about Artificial Intelligence'")
    print("   - 'What is happening with technology?'")
    print("   - 'News about climate change'")
    print()


if __name__ == '__main__':
    asyncio.run(test_news_agent())

