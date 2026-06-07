"""
Асинхронный TCP-чат сервер.
"""

import asyncio

HOST = "127.0.0.1"
PORT = 9999

clients = {}


async def broadcast(message: bytes, sender_writer: asyncio.StreamWriter) -> None:
    disconnected = []
    for writer, (reader, _) in clients.items():
        if writer is sender_writer:
            continue
        try:
            writer.write(message)
            await writer.drain()
        except (ConnectionResetError, BrokenPipeError, OSError):
            disconnected.append(writer)
    for writer in disconnected:
        await remove_client(writer, "соединение потеряно")


async def remove_client(writer: asyncio.StreamWriter, reason: str = "отключился") -> None:
    if writer in clients:
        reader, _ = clients.pop(writer)
        addr = writer.get_extra_info("peername")
        print(f"[ОТКЛЮЧЕНИЕ] {addr} - {reason}")
        try:
            writer.close()
            await writer.wait_closed()
        except OSError:
            pass


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    addr = writer.get_extra_info("peername")
    clients[writer] = (reader, writer)
    print(f"[ПОДКЛЮЧЕНИЕ] {addr} | Всего клиентов: {len(clients)}")

    join_msg = f"[СЕРВЕР] {addr} присоединился к чату\n".encode()
    await broadcast(join_msg, writer)

    try:
        while True:
            data = await reader.readline()
            if not data:
                break
            message = data.decode().strip()
            if message == "/quit":
                print(f"[ОТКЛЮЧЕНИЕ] {addr} - запросил выход")
                break
            if message:
                print(f"[СООБЩЕНИЕ] {addr}: {message}")
                formatted = f"{addr}: {message}\n".encode()
                await broadcast(formatted, writer)
    except (ConnectionResetError, asyncio.IncompleteReadError, OSError):
        pass
    finally:
        await remove_client(writer)
        leave_msg = f"[СЕРВЕР] {addr} покинул чат\n".encode()
        await broadcast(leave_msg, writer)
        print(f"[СЕРВЕР] Клиентов осталось: {len(clients)}")


async def main() -> None:
    server = await asyncio.start_server(handle_client, HOST, PORT)
    addr = server.sockets[0].getsockname()
    print(f"[СЕРВЕР] Запущен на {addr[0]}:{addr[1]}")
    print("[СЕРВЕР] Ctrl+C для остановки\n")

    async with server:
        try:
            await server.serve_forever()
        except asyncio.CancelledError:
            pass
        finally:
            print("\n[СЕРВЕР] Завершение работы...")
            shutdown_msg = "[СЕРВЕР] Сервер останавливается. До свидания!\n".encode()
            for writer in list(clients.keys()):
                try:
                    writer.write(shutdown_msg)
                    await writer.drain()
                    writer.close()
                    await writer.wait_closed()
                except OSError:
                    pass
            clients.clear()
            print("[СЕРВЕР] Остановлен")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[СЕРВЕР] Получен сигнал остановки")