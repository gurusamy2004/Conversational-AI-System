import requests
import json
import sys

url = "http://localhost:8000/chat"
messages = []

print("="*50)
print("Welcome to the SHL Chat Tester!")
print("Type 'quit' or 'exit' to end the conversation.")
print("="*50)

while True:
    try:
        user_input = input("\nYou: ")
    except (EOFError, KeyboardInterrupt):
        break
        
    if user_input.lower() in ['quit', 'exit']:
        break
        
    messages.append({"role": "user", "content": user_input})
    
    try:
        response = requests.post(url, json={"messages": messages})
    except requests.exceptions.ConnectionError:
        print("\n[Error] Could not connect to the server. Is main.py running on port 8000?")
        sys.exit(1)
    
    if response.status_code == 200:
        data = response.json()
        agent_reply = data.get("reply", "")
        recommendations = data.get("recommendations", [])
        end_of_conv = data.get("end_of_conversation", False)
        
        print(f"\nAgent: {agent_reply}")
        
        # We append the agent's response to our local history so the next request sends the full context
        messages.append({"role": "model", "content": agent_reply})
        
        if recommendations:
            print("\n>>> Recommendations Provided:")
            for i, rec in enumerate(recommendations, 1):
                print(f"  {i}. {rec.get('name')} (URL: {rec.get('url')})")
                
        if end_of_conv:
            print("\n[The agent signaled that the conversation is complete.]")
            
    else:
        print(f"\n[Server Error {response.status_code}]: {response.text}")
