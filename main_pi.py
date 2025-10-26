from servo import MultiBoardServoController
from Receiver import WebSocketClient

if __name__ == "__main__":
    # 初始化舵机控制器
    servo_controller = MultiBoardServoController()

    # 创建 WebSocket 客户端实例
    client = WebSocketClient(uri="ws://192.168.8.189:8765", callback=servo_controller.update_angles)

    try:
        # 运行客户端
        client.run()
    except KeyboardInterrupt:
        print("程序已终止，正在关闭舵机控制器...")
        servo_controller.close()
        print("程序已退出。")
    # client.run()