"""
momo_wallet.py
--------------
Ví MoMo Giả Lập — CLI application.

Chức năng:
    1. Nạp tiền vào ví (Deposit)
    2. Chuyển tiền (Transfer)
    3. Xem số dư hiện tại (Check Balance)
    4. Thoát chương trình (Exit)

Yêu cầu: Python 3.8+
"""

import logging
import re
import sys

# ---------------------------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------------------------
LOG_FILE = "momo_transactions.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8",
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Custom Exceptions
# ---------------------------------------------------------------------------
class InvalidAmountError(Exception):
    """Raised when a transaction amount is zero or negative."""


class InsufficientBalanceError(Exception):
    """Raised when the wallet balance is less than the transfer amount."""


# ---------------------------------------------------------------------------
# Core Classes
# ---------------------------------------------------------------------------
class Wallet:
    """Represents a MoMo e-wallet with deposit and transfer capabilities."""

    def __init__(self, initial_balance: float = 0) -> None:
        """
        Initialise the wallet.

        Args:
            initial_balance: Starting balance in VND (default 0).
        """
        self._balance: float = initial_balance

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------
    @property
    def balance(self) -> float:
        """Return the current wallet balance."""
        return self._balance

    # ------------------------------------------------------------------
    # Business logic
    # ------------------------------------------------------------------
    def deposit(self, amount: float) -> None:
        """
        Add *amount* VND to the wallet balance.

        Args:
            amount: The amount to deposit (must be > 0).

        Raises:
            InvalidAmountError: If *amount* is <= 0.
        """
        if amount <= 0:
            raise InvalidAmountError(amount)
        self._balance += amount

    def transfer(self, amount: float, recipient_phone: str) -> None:
        """
        Deduct *amount* VND from the wallet and send to *recipient_phone*.

        Args:
            amount: The amount to transfer (must be > 0).
            recipient_phone: Validated 10-digit phone number string.

        Raises:
            InvalidAmountError: If *amount* is <= 0.
            InsufficientBalanceError: If *amount* > current balance.
        """
        if amount <= 0:
            raise InvalidAmountError(amount)
        if amount > self._balance:
            raise InsufficientBalanceError(amount, self._balance)
        self._balance -= amount


# ---------------------------------------------------------------------------
# Transaction Logger (thin wrapper for readability)
# ---------------------------------------------------------------------------
class TransactionLogger:
    """Provides named helpers that write structured entries to the log file."""

    @staticmethod
    def info(message: str) -> None:
        """Log an INFO-level message."""
        logger.info(message)

    @staticmethod
    def warning(message: str) -> None:
        """Log a WARNING-level message."""
        logger.warning(message)

    @staticmethod
    def error(message: str) -> None:
        """Log an ERROR-level message."""
        logger.error(message)


# ---------------------------------------------------------------------------
# Input helpers
# ---------------------------------------------------------------------------
def _read_positive_amount(prompt: str) -> float:
    """
    Repeatedly prompt until the user supplies a valid positive number.

    Handles ValueError (non-numeric input) inline and re-prompts.
    The caller is responsible for raising InvalidAmountError when the
    amount is valid but non-positive.

    Args:
        prompt: Text displayed to the user.

    Returns:
        A positive float entered by the user.
    """
    tx_log = TransactionLogger()
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
        except ValueError:
            tx_log.error(
                "ValueError: Invalid numeric input for deposit."
            )
            print("Lỗi: Vui lòng nhập số tiền hợp lệ.")
            continue
        return value


def _read_phone_number() -> str:
    """
    Prompt until the user provides a valid 10-digit phone number.

    Returns:
        A string of exactly 10 digits.
    """
    pattern = re.compile(r"^\d{10}$")
    while True:
        phone = input("Nhập số điện thoại người nhận: ").strip()
        if pattern.match(phone):
            return phone
        print("Lỗi: Số điện thoại phải gồm đúng 10 chữ số.")


# ---------------------------------------------------------------------------
# Feature handlers
# ---------------------------------------------------------------------------
def handle_deposit(wallet: Wallet) -> None:
    """
    Handle the Deposit (Nạp tiền) flow.

    Args:
        wallet: The active Wallet instance to update.
    """
    tx_log = TransactionLogger()
    print("\n--- NẠP TIỀN VÀO VÍ ---")
    amount = _read_positive_amount("Nhập số tiền cần nạp: ")
    try:
        wallet.deposit(amount)
    except InvalidAmountError:
        tx_log.error(
            f"InvalidAmountError: Attempted to process {amount:.0f} VND."
        )
        print("Lỗi: Số tiền giao dịch phải lớn hơn 0.")
        return

    tx_log.info(
        f"Deposit successful: +{amount:.0f} VND. "
        f"Current Balance: {wallet.balance:.0f}"
    )
    print(f"\nNạp tiền thành công: +{amount:,.0f} VND")
    print(f"Số dư hiện tại: {wallet.balance:,.0f} VND")


def handle_transfer(wallet: Wallet) -> None:
    """
    Handle the Transfer (Chuyển tiền) flow.

    Args:
        wallet: The active Wallet instance to update.
    """
    tx_log = TransactionLogger()
    print("\n--- CHUYỂN TIỀN ---")
    phone = _read_phone_number()
    amount = _read_positive_amount("Nhập số tiền cần chuyển: ")

    try:
        wallet.transfer(amount, phone)
    except InvalidAmountError:
        tx_log.error(
            f"InvalidAmountError: Attempted to process {amount:.0f} VND."
        )
        print("Lỗi: Số tiền giao dịch phải lớn hơn 0.")
        return
    except InsufficientBalanceError:
        tx_log.error(
            f"InsufficientBalanceError: Attempted to transfer "
            f"{amount:.0f} VND with balance "
            f"{wallet.balance:.0f} VND."
        )
        print("\nGiao dịch thất bại: Số dư của bạn không đủ.")
        print(f"Số dư hiện tại: {wallet.balance:,.0f} VND")
        return

    # High-value transaction warning (logged before success entry)
    high_value_threshold = 10_000_000
    if amount >= high_value_threshold:
        tx_log.warning(
            f"High value transaction detected: "
            f"{amount:.0f} VND to {phone}"
        )

    tx_log.info(
        f"Transfer successful: -{amount:.0f} VND to {phone}. "
        f"Current Balance: {wallet.balance:.0f}"
    )
    print(f"\nChuyển tiền thành công tới số điện thoại {phone}.")
    print(f"Số tiền đã chuyển: {amount:,.0f} VND")
    print(f"Số dư còn lại: {wallet.balance:,.0f} VND")


def handle_check_balance(wallet: Wallet) -> None:
    """
    Display the current wallet balance and log the action.

    Args:
        wallet: The active Wallet instance.
    """
    tx_log = TransactionLogger()
    print("\n--- SỐ DƯ VÍ MOMO ---")
    print(f"Số dư hiện tại: {wallet.balance:,.0f} VND")
    tx_log.info(
        f"Balance checked. Current Balance: {wallet.balance:.0f}"
    )


def handle_exit() -> None:
    """Log system shutdown and terminate the program."""
    tx_log = TransactionLogger()
    print("\nCảm ơn bạn đã sử dụng dịch vụ!")
    tx_log.info("System shutdown")
    sys.exit(0)


# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------
def display_menu() -> None:
    """Print the main CLI menu to stdout."""
    print("\n========== VÍ MOMO GIẢ LẬP ==========")
    print("1. Nạp tiền vào ví")
    print("2. Chuyển tiền")
    print("3. Xem số dư hiện tại")
    print("4. Thoát chương trình")
    print("=" * 40)


def run() -> None:
    """
    Entry point — initialise wallet and start the interactive CLI loop.
    """
    wallet = Wallet(initial_balance=0)
    dispatch = {
        "1": lambda: handle_deposit(wallet),
        "2": lambda: handle_transfer(wallet),
        "3": lambda: handle_check_balance(wallet),
        "4": handle_exit,
    }

    while True:
        display_menu()
        choice = input("Chọn chức năng (1-4): ").strip()
        action = dispatch.get(choice)
        if action:
            action()
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn từ 1 đến 4.")


# ---------------------------------------------------------------------------
# Script entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    run()
