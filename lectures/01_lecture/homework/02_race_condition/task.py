"""
Домашнее задание 2: Race Condition и Lock 🔒

Несколько потоков одновременно изменяют общий счётчик.
Без синхронизации данные портятся из-за гонки (race condition).

Задания:
    2.1 — Увидеть race condition (запустить и наблюдать)
    2.2 — Исправить через Lock
    2.3 — Реализовать потокобезопасный банковский счёт

📖 См. лекцию 1, раздел 3 (Threading) и пример:
   lectures/01_lecture/examples/02_threading/02_thread_pool.py
   (Часть 3 Race condition — показана гонка и Lock)
"""

import threading
import time


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 2.1 — Имитация гонки
# ═══════════════════════════════════════════════════════════


def increment_with_race(counter: list[int], times: int) -> None:
    for _ in range(times):
        current = counter[0]
        time.sleep(0.000001)
        counter[0] = current + 1


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 2.2 — Исправление через Lock
# ═══════════════════════════════════════════════════════════


def increment_safe(counter: list[int], times: int, lock: threading.Lock) -> None:
    for _ in range(times):
        with lock:
            counter[0] += 1


# ═══════════════════════════════════════════════════════════
# ЗАДАНИЕ 2.3 — Банковский счёт (повышенная сложность)
# ═══════════════════════════════════════════════════════════


class InsufficientFundsError(Exception):
    """Исключение: недостаточно средств на счёте."""
    pass


class BankAccount:
    def __init__(self, initial_balance: float = 0.0) -> None:
        self.balance = initial_balance
        self._lock = threading.Lock()

    def deposit(self, amount: float) -> None:
        with self._lock:
            self.balance += amount

    def withdraw(self, amount: float) -> None:
        with self._lock:
            if amount > self.balance:
                raise InsufficientFundsError(
                    f"Cannot withdraw {amount}: balance is {self.balance}"
                )
            self.balance -= amount

    def get_balance(self) -> float:
        with self._lock:
            return self.balance
