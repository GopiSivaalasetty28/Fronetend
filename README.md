# ATM Cash Dispenser

A robust ATM cash dispensing system that handles denomination constraints and non-dispensable amounts.

## Features

- **Minimum note dispensing**: Uses greedy algorithm to dispense the fewest notes possible
- **Empty cassette handling**: Automatically skips empty denomination cassettes and falls back to smaller notes
- **Non-dispensable amount rejection**: Validates amounts using modulo against the smallest available denomination
- **Rollback mechanism**: Restores cassette counts if dispensing fails, preventing partial state corruption
- **Cassette management**: Track and update remaining notes after each dispense

## Usage

```python
from atm_dispenser import ATMDispenser

# Initialize ATM with denomination cassettes (value: count)
atm = ATMDispenser({500: 10, 200: 20, 100: 50, 50: 100})

# Dispense an amount
result = atm.dispense(1300)
# Returns: {500: 2, 200: 1, 100: 1}

# Check cassette status
status = atm.get_cassette_status()
# Returns: {500: 8, 200: 19, 100: 49, 50: 100}

# Reload a cassette
atm.reload_cassette(500, 5)
```

## Error Handling

The system raises `ValueError` for:
- Non-positive amounts
- Amounts not divisible by the smallest available denomination
- Amounts that cannot be expressed with available denominations
- Insufficient total cash in the ATM

## Algorithm

The dispense algorithm:
1. Validates the amount is positive
2. Checks if amount is a multiple of the smallest available denomination (modulo check)
3. Creates a snapshot of current cassette states for rollback
4. Iterates denominations from highest to lowest:
   - Skips empty cassettes
   - Takes `min(amount // denomination, available_count)` notes
   - Updates remaining amount and cassette count
5. If remainder exists after loop, rolls back all changes and raises error

## Limitations

- **Concurrent withdrawals**: Not thread-safe. Multiple simultaneous withdrawals could double-spend cassettes. Requires locking mechanism for production use.
- **Integer overflow**: Python handles big integers natively, but this should be guarded for languages with fixed-size integers.

## Testing

Run the test suite:
```bash
python test_atm_dispenser.py
```

All 14 tests cover the core use cases and edge cases.
