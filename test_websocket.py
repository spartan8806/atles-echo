"""Test WebSocket connection to ATLES-ECHO backend"""
import asyncio
import websockets
import json

async def test_websocket():
    uri = "ws://localhost:8000/ws/events"
    print(f"Connecting to {uri}...")
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ Connected successfully!")
            print("Waiting for messages (press Ctrl+C to stop)...")
            
            while True:
                message = await websocket.recv()
                data = json.loads(message)
                print(f"\n📨 Received event:")
                print(f"  Type: {data.get('type')}")
                print(f"  Data: {data.get('data')}")
                print(f"  Time: {data.get('timestamp')}")
                
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_websocket())


