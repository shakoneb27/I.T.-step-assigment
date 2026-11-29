import asyncio
import websockets

clients = {}

async def send_to_all(message):
    for websocket in list(clients):
        try:
            await websocket.send(message)
        except websockets.exceptions.ConnectionClosed:
            pass

async def handle_client(websocket):
    try:
        username = await websocket.recv()
    except websockets.exceptions.ConnectionClosed:
        return
    username = username.strip()
    if username == "":
        username = "Anonymous"

    clients[websocket] = username
    print(username + " joined")
    await send_to_all(username + " joined the chat")

    try:
        async for message in websocket:
            message = message.strip()
            if message == "":
                continue

            if message.startswith("/echo"):
                text = message[5:].strip()
                await websocket.send(text.upper())
            elif message == "/users":
                names = ", ".join(clients.values())
                await websocket.send("Online users: " + names)
            elif message.startswith("/"):
                await websocket.send("Unknown command. Use /echo <text> or /users")
            else:
                await send_to_all("[" + username + "]: " + message)
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        del clients[websocket]
        print(username + " left")
        await send_to_all(username + " left the chat")


async def main():
    async with websockets.serve(handle_client, "localhost", 8765):
        print("Server started on ws://localhost:8765")
        await asyncio.Future()  


try:
    asyncio.run(main())
except KeyboardInterrupt:
    print("Server stopped.")