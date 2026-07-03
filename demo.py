from atm_dispenser import ATMDispenser

print("=== ATM Cash Dispenser Demo ===\n")

# Initialize ATM with denomination cassettes
atm = ATMDispenser({500: 10, 200: 20, 100: 50, 50: 100})
print("Initial cassette status:", atm.get_cassette_status())

# Test 1: Basic dispense
print("\n--- Test 1: Dispense ₹1300 ---")
result = atm.dispense(1300)
print(f"Notes dispensed: {result}")
print(f"Total notes: {sum(result.values())}")
print(f"Cassette status after: {atm.get_cassette_status()}")

# Test 2: Empty cassette fallback
print("\n--- Test 2: Empty cassette fallback ---")
atm2 = ATMDispenser({500: 0, 200: 10, 100: 20})
print("Initial status (500 empty):", atm2.get_cassette_status())
result = atm2.dispense(500)
print(f"Dispensed ₹500: {result}")
print(f"Cassette status after: {atm2.get_cassette_status()}")

# Test 3: Non-dispensable amount
print("\n--- Test 3: Non-dispensable amount ---")
atm3 = ATMDispenser({500: 10, 100: 20})
try:
    atm3.dispense(130)
except ValueError as e:
    print(f"Error (expected): {e}")

# Test 4: Greedy with depleted denomination
print("\n--- Test 4: Greedy with depleted denomination ---")
atm4 = ATMDispenser({500: 1, 200: 5, 100: 10})
print("Initial status (only 1×500):", atm4.get_cassette_status())
result = atm4.dispense(1200)
print(f"Dispensed ₹1200: {result}")
print(f"Cassette status after: {atm4.get_cassette_status()}")

print("\n=== Demo Complete ===")
