from fastapi import WebSocket


connections = []


async def websocket_endpoint(websocket: WebSocket):

    await websocket.accept()

    connections.append(websocket)

    while True:

        data = await websocket.receive_text()

        await websocket.send_text(

            f"AK OS: {data}"
        )