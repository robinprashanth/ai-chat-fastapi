#!/usr/bin/env python3
"""
Comprehensive test for currency tool integration with ChatAgent
"""

import asyncio
from app.agents.chat_agent import ChatAgent

async def test_currency_integration():
    """Test currency tool integration with various currency pairs"""
    print("Testing currency tool integration with ChatAgent...")
    
    # Initialize the agent
    agent = ChatAgent(model="gpt-4o")
    
    # Test various currency exchange requests
    test_requests = [
        "What is the current exchange rate from USD to INR?",
        "How much is 1 EUR worth in GBP?",
        "What's the Bitcoin to USD exchange rate?",
        "Convert JPY to USD for me",
        "What's the exchange rate between CAD and AUD?"
    ]
    
    for i, request in enumerate(test_requests, 1):
        print(f"\n--- Test {i}: {request} ---")
        
        try:
            result = await agent.process_message(
                message=request,
                conversation_history=[],
                use_tools=True,
                model_name="gpt-4o"
            )
            
            print(f"✅ Response: {result['response']}")
            print(f"🔧 Tools used: {len(result.get('tools_used', []))}")
            if result.get('tools_used'):
                for tool in result['tools_used']:
                    print(f"   - {tool['tool']}: {tool['arguments']}")
            print(f"⏱️  Processing time: {result['metadata']['processing_time_ms']}ms")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
        
        # Clear conversation history for next test
        agent.clear_history()
    
    print(f"\n=== SUMMARY ===")
    print("Currency tool integration test completed!")

if __name__ == "__main__":
    asyncio.run(test_currency_integration())
