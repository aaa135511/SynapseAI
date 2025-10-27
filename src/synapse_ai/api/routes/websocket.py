# src/synapse_ai/api/routes/websocket.py
import json
from typing import List
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

class ConnectionManager:
    """
    管理 WebSocket 连接、断开和广播消息。
    """
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """接受新的 WebSocket 连接。"""
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"New client connected. Total clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """断开 WebSocket 连接。"""
        self.active_connections.remove(websocket)
        print(f"Client disconnected. Total clients: {len(self.active_connections)}")

    async def broadcast(self, data: dict):
        """向所有连接的客户端广播消息。"""
        message = json.dumps(data, ensure_ascii=False)
        # --- 关键修改：移除了循环内的打印语句，以保持日志清洁 ---
        # print(f"Broadcasting message: {message}")
        for connection in self.active_connections:
            await connection.send_text(message)

# 创建一个全局的连接管理器实例
connection_manager = ConnectionManager()

# 创建 WebSocket 路由
router = APIRouter()

@router.websocket("/ws/flight-issues")
async def websocket_endpoint(websocket: WebSocket):
    await connection_manager.connect(websocket)
    try:
        while True:
            # 等待客户端消息 (虽然在这个场景下我们主要是服务器推送)
            # 这可以用来处理心跳或其他客户端指令
            await websocket.receive_text()
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)