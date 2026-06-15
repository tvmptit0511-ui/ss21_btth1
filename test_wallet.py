"""
test_wallet.py
--------------
Unit tests for the Wallet class in momo_wallet.py.

Run with:
    python -m unittest test_wallet.py -v
"""

import unittest

from momo_wallet import (
    InsufficientBalanceError,
    InvalidAmountError,
    Wallet,
)


class TestWallet(unittest.TestCase):
    """Test suite for the Wallet class."""

    def setUp(self) -> None:
        """Create a fresh Wallet before each test."""
        self.wallet = Wallet(initial_balance=0)

    # ------------------------------------------------------------------
    # Deposit tests
    # ------------------------------------------------------------------
    def test_deposit_success(self) -> None:
        """Depositing a valid amount must increase the balance correctly."""
        self.wallet.deposit(500_000)
        self.assertEqual(self.wallet.balance, 500_000)

    def test_deposit_multiple_times(self) -> None:
        """Multiple deposits must accumulate correctly."""
        self.wallet.deposit(200_000)
        self.wallet.deposit(300_000)
        self.assertEqual(self.wallet.balance, 500_000)

    def test_invalid_amount_negative_deposit(self) -> None:
        """Depositing a negative amount must raise InvalidAmountError."""
        with self.assertRaises(InvalidAmountError):
            self.wallet.deposit(-100_000)

    def test_invalid_amount_zero_deposit(self) -> None:
        """Depositing zero must raise InvalidAmountError."""
        with self.assertRaises(InvalidAmountError):
            self.wallet.deposit(0)

    # ------------------------------------------------------------------
    # Transfer tests
    # ------------------------------------------------------------------
    def test_transfer_success(self) -> None:
        """A valid transfer must deduct the correct amount."""
        self.wallet.deposit(500_000)
        self.wallet.transfer(200_000, "0987654321")
        self.assertEqual(self.wallet.balance, 300_000)

    def test_transfer_insufficient_balance(self) -> None:
        """
        Transferring more than the balance must raise
        InsufficientBalanceError.
        """
        self.wallet.deposit(300_000)
        with self.assertRaises(InsufficientBalanceError):
            self.wallet.transfer(500_000, "0987654321")

    def test_transfer_exact_balance(self) -> None:
        """Transferring exactly the full balance must succeed and result
        in a zero balance."""
        self.wallet.deposit(500_000)
        self.wallet.transfer(500_000, "0912345678")
        self.assertEqual(self.wallet.balance, 0)

    def test_invalid_amount_negative_transfer(self) -> None:
        """Transferring a negative amount must raise InvalidAmountError."""
        self.wallet.deposit(500_000)
        with self.assertRaises(InvalidAmountError):
            self.wallet.transfer(-50_000, "0987654321")

    def test_invalid_amount_zero_transfer(self) -> None:
        """Transferring zero must raise InvalidAmountError."""
        self.wallet.deposit(500_000)
        with self.assertRaises(InvalidAmountError):
            self.wallet.transfer(0, "0987654321")

    # ------------------------------------------------------------------
    # Balance integrity tests
    # ------------------------------------------------------------------
    def test_balance_unchanged_after_failed_transfer(self) -> None:
        """Balance must remain unchanged when a transfer fails."""
        self.wallet.deposit(300_000)
        try:
            self.wallet.transfer(500_000, "0987654321")
        except InsufficientBalanceError:
            pass
        self.assertEqual(self.wallet.balance, 300_000)

    def test_initial_balance_is_zero(self) -> None:
        """A newly created wallet must have a zero balance."""
        fresh_wallet = Wallet()
        self.assertEqual(fresh_wallet.balance, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
