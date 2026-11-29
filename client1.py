import asyncio
import websockets

async def receive_messages(websocket):
    try:
        async for message in websocket:
            print(message)
    except websockets.exceptions.ConnectionClosed:
        pass
    print("Connection closed. Press Enter to exit.")

async def main():
    username = input("Enter your username: ").strip()
    if username == "":
        username = "Anonymous"

    try:
        async with websockets.connect("ws://localhost:8765") as websocket:
            await websocket.send(username)
            print("Connected. Commands: /echo <text>, /users, exit")

            receive_task = asyncio.create_task(receive_messages(websocket))

            while True:
                text = await asyncio.to_thread(input, "")
                if text.strip() == "exit":
                    break
                if receive_task.done():
                    break  
                if text.strip() == "":
                    continue
                try:
                    await websocket.send(text)
                except websockets.exceptions.ConnectionClosed:
                    break

            receive_task.cancel()
            try:
                await receive_task
            except asyncio.CancelledError:
                pass
    except OSError:
        print("Can not connect to the server. Is server1.py running?")

    print("Goodbye!")


try:
    asyncio.run(main())
except KeyboardInterrupt:
    print("\nGoodbye!")
