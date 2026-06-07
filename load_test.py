import asyncio
import time

HOST = "127.0.0.1"
PORT = 9999
MESSAGES_PER_CLIENT = 10


async def dummy_client(client_id: int) -> list:
    reader, writer = await asyncio.open_connection(HOST, PORT)
    latencies = []
    for i in range(MESSAGES_PER_CLIENT):
        msg = f"test_{client_id}_{i}"
        t1 = time.monotonic()
        writer.write((msg + "\n").encode())
        await writer.drain()
        await reader.readline()
        t2 = time.monotonic()
        latencies.append((t2 - t1) * 1000)
    writer.close()
    await writer.wait_closed()
    return latencies


async def run_test(n_clients: int) -> tuple:
    tasks = [dummy_client(i) for i in range(n_clients)]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    all_latencies = []
    errors = 0
    for result in results:
        if isinstance(result, Exception):
            errors += 1
        else:
            all_latencies.extend(result)
    if all_latencies:
        avg_latency = sum(all_latencies) / len(all_latencies)
        max_latency = max(all_latencies)
    else:
        avg_latency = 0
        max_latency = 0
    return avg_latency, max_latency, errors


async def main():
    client_counts = [1, 5, 10, 20, 50]
    print("Клиентов | Средняя задержка (мс) | Макс. задержка (мс) | Ошибок")
    print("-" * 65)
    for n in client_counts:
        print(f"Тестируем {n} клиентов...", end=" ", flush=True)
        avg, max_lat, errors = await run_test(n)
        print("готово")
        print(f"{n:8d} | {avg:20.2f} | {max_lat:18.2f} | {errors:6d}")
    print("\nГотово.")


if __name__ == "__main__":
    print("Сервер должен быть запущен (py server.py)")
    print("Нажмите Enter для начала теста...")
    input()
    asyncio.run(main())