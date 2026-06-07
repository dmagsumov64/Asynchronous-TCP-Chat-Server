"""
Клиент асинхронного чата.
"""

import asyncio
import sys

HOST = "127.0.0.1"
PORT = 9999


async def receive_messages(reader: asyncio.StreamReader) -> None:
    try:
        while True:
            data = await reader.readline()
            if not data:
                print("\n[КЛИЕНТ] Соединение с сервером потеряно")
                break
            print(data.decode().strip())
    except (ConnectionResetError, asyncio.IncompleteReadError, OSError):
        print("\n[КЛИЕНТ] Соединение разорвано")


async def send_messages(writer: asyncio.StreamWriter) -> None:
    loop = asyncio.get_running_loop()
    print("[КЛИЕНТ] Введите имя и начните общение (/quit для выхода):")
    try:
        while True:
            message = await loop.run_in_executor(None, sys.stdin.readline)
            if not message:
                break
            message = message.strip()
            if message.lower() == "/quit":
                break
            if message:
                writer.write((message + "\n").encode())
                await writer.drain()
    except KeyboardInterrupt:
        pass
    finally:
        # Отправляем системное сообщение о выходе перед закрытием
        try:
            leave_msg = "/quit\n".encode()
            writer.write(leave_msg)
            await writer.drain()
        except OSError:
            pass
        print("\n[КЛИЕНТ] Отключение...")
        try:
            writer.close()
            await writer.wait_closed()
        except OSError:
            pass


async def main() -> None:
    reader, writer = await asyncio.open_connection(HOST, PORT)
    print(f"[КЛИЕНТ] Подключён к {HOST}:{PORT}")
    async with asyncio.TaskGroup() as tg:
        tg.create_task(receive_messages(reader))
        tg.create_task(send_messages(writer))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass