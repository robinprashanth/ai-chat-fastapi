import asyncio

async def fetch_data():
    await asyncio.sleep(2)  # Simulated network delay
    return "data"

async def main():
    task1 = asyncio.create_task(fetch_data())
    task2 = asyncio.create_task(fetch_data())
    result1 = await task1
    result2 = await task2
    print(result1, result2)

asyncio.run(main())