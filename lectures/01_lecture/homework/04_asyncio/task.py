"""
Домашнее задание 4: Asyncio 🔄
"""

import asyncio


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.1 — Первая корутина
# ═══════════════════════════════════════════════════════════


async def fetch_one_async(url: str) -> str:
    await asyncio.sleep(0.01)
    return f"data:{url}"


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.2 — Параллельный запуск
# ═══════════════════════════════════════════════════════════


async def fetch_all_async(urls: list[str]) -> list[str]:
    return list(await asyncio.gather(*(fetch_one_async(url) for url in urls)))


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.3 — Групповой запуск (TaskGroup)
# ═══════════════════════════════════════════════════════════


async def fetch_with_delay(name: str, delay: float, fail: bool = False) -> str:
    await asyncio.sleep(delay)
    if fail:
        raise ValueError(f"Ошибка загрузки {name}")
    return f"data:{name}"


async def run_task_group(names: list[str]) -> dict[str, str | None]:
    results: dict[str, str | None] = {}
    tasks: dict[str, asyncio.Task] = {}

    try:
        async with asyncio.TaskGroup() as tg:
            for name in names:
                task = tg.create_task(
                    fetch_with_delay(name, delay=0.1, fail=("bad" in name))
                )
                tasks[name] = task
    except* ValueError:
        pass

    for name, task in tasks.items():
        if task.done() and not task.cancelled() and task.exception() is None:
            results[name] = task.result()
        else:
            results[name] = None

    # If all failed, return empty dict
    if all(v is None for v in results.values()):
        return {}

    return results


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.4 — Таймауты
# ═══════════════════════════════════════════════════════════


async def fetch_with_timeout(url: str, delay: float, timeout: float) -> str:
    async def _fetch():
        await asyncio.sleep(delay)
        return f"data:{url}"

    return await asyncio.wait_for(_fetch(), timeout=timeout)


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.5 — Отмена задач
# ═══════════════════════════════════════════════════════════


async def cancellable_worker(name: str, steps: int) -> str:
    try:
        for i in range(steps):
            await asyncio.sleep(0.1)
            print(f"  {name}: шаг {i + 1}/{steps}")
    except asyncio.CancelledError:
        print(f"  {name}: очищаю ресурсы...")
        raise
    return f"{name}: готов после {steps} шагов"


async def run_with_cancel(name: str, steps: int, cancel_after: float) -> str | None:
    task = asyncio.create_task(cancellable_worker(name, steps))
    await asyncio.sleep(cancel_after)
    task.cancel()
    try:
        return await task
    except asyncio.CancelledError:
        return None


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.6 — Асинхронный as_completed
# ═══════════════════════════════════════════════════════════


async def fast_or_slow(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    return f"{name}: готов за {delay}с"


async def fetch_as_completed(tasks: list[tuple[str, float]]) -> list[str]:
    if not tasks:
        return []
    coros = [fast_or_slow(name, delay) for name, delay in tasks]
    results = []
    for coro in asyncio.as_completed(coros):
        result = await coro
        results.append(result)
    return results


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 4.7 — Смешивание sync и async (повышенная сложность)
# ═══════════════════════════════════════════════════════════


def blocking_compute(x: int) -> int:
    import math
    import time

    time.sleep(0.01)
    for i in range(2, int(math.sqrt(x)) + 1):
        if x % i == 0:
            return 0
    return x


async def async_process_numbers(numbers: list[int], max_workers: int = 4) -> list[int]:
    from concurrent.futures import ThreadPoolExecutor

    loop = asyncio.get_running_loop()
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        tasks = [loop.run_in_executor(executor, blocking_compute, n) for n in numbers]
        return list(await asyncio.gather(*tasks))
