import unittest
from atm_dispenser import ATMDispenser


class TestATMDispenser(unittest.TestCase):
    
    def test_basic_dispense_minimum_notes(self):
        """Test: Break withdrawal amount into minimum number of notes."""
        atm = ATMDispenser({500: 10, 200: 20, 100: 50, 50: 100})
        result = atm.dispense(1300)
        
        # Should use 2x500 + 1x200 + 1x100 = 4 notes (minimum)
        self.assertEqual(result, {500: 2, 200: 1, 100: 1})
        self.assertEqual(atm.get_cassette_status(), {500: 8, 200: 19, 100: 49, 50: 100})
    
    def test_skip_empty_denomination(self):
        """Test: Skip denomination whose cassette is empty and fall back to smaller notes."""
        atm = ATMDispenser({500: 0, 200: 10, 100: 20, 50: 50})
        result = atm.dispense(500)
        
        # 500 is empty, should use 2x200 + 1x100
        self.assertEqual(result, {200: 2, 100: 1})
        self.assertEqual(atm.get_cassette_status(), {500: 0, 200: 8, 100: 19, 50: 50})
    
    def test_reject_non_dispensable_amount_modulo(self):
        """Test: Reject amounts not multiple of smallest available note."""
        atm = ATMDispenser({500: 10, 200: 20, 100: 50})
        
        # 130 is not a multiple of 100 (smallest available)
        with self.assertRaises(ValueError) as context:
            atm.dispense(130)
        self.assertIn("not a multiple of smallest available denomination", str(context.exception))
        
        # Cassettes should remain unchanged
        self.assertEqual(atm.get_cassette_status(), {500: 10, 200: 20, 100: 50})
    
    def test_reject_non_dispensable_amount_insufficient_combination(self):
        """Test: Reject amounts that cannot be expressed in available notes."""
        atm = ATMDispenser({500: 10, 100: 20})
        
        # 130 cannot be made with 500 and 100 only (caught by modulo check)
        with self.assertRaises(ValueError) as context:
            atm.dispense(130)
        self.assertIn("not a multiple of smallest available denomination", str(context.exception))
        
        # Cassettes should remain unchanged (rollback)
        self.assertEqual(atm.get_cassette_status(), {500: 10, 100: 20})
    
    def test_reject_non_dispensable_amount_combination_fails(self):
        """Test: Reject amounts that pass modulo but fail combination check."""
        # 100 is smallest, 1200 passes modulo but can't be made with 1x500 + 5x100 = 1000 (not enough)
        # Greedy: 1x500 (remaining 700), then 5x100 (remaining 200), fails
        atm = ATMDispenser({500: 1, 100: 5})
        
        with self.assertRaises(ValueError) as context:
            atm.dispense(1200)
        self.assertIn("cannot be dispensed with available denominations", str(context.exception))
        
        # Cassettes should remain unchanged (rollback)
        self.assertEqual(atm.get_cassette_status(), {500: 1, 100: 5})
    
    def test_update_cassette_counts_after_dispense(self):
        """Test: Update remaining cassette counts after each dispense."""
        atm = ATMDispenser({500: 5, 200: 10, 100: 20})
        
        # First dispense: 1000 = 2x500
        atm.dispense(1000)
        self.assertEqual(atm.get_cassette_status(), {500: 3, 200: 10, 100: 20})
        
        # Second dispense: 400 = 2x200
        atm.dispense(400)
        self.assertEqual(atm.get_cassette_status(), {500: 3, 200: 8, 100: 20})
        
        # Third dispense: 300 = 1x200 + 1x100
        atm.dispense(300)
        self.assertEqual(atm.get_cassette_status(), {500: 3, 200: 7, 100: 19})
    
    def test_greedy_failure_when_denomination_depleted(self):
        """Test: Greedy algorithm handles when higher denomination runs out mid-calculation."""
        atm = ATMDispenser({500: 1, 200: 5, 100: 10})
        
        # Request 1200: only 1x500 available, should fallback to 200s and 100s
        result = atm.dispense(1200)
        self.assertEqual(result, {500: 1, 200: 3, 100: 1})
        self.assertEqual(atm.get_cassette_status(), {500: 0, 200: 2, 100: 9})
    
    def test_insufficient_cash(self):
        """Test: Reject when ATM doesn't have enough total cash."""
        atm = ATMDispenser({100: 5, 50: 10})  # Total: 1000
        
        with self.assertRaises(ValueError):
            atm.dispense(1500)  # Request more than total available
    
    def test_exact_denomination_match(self):
        """Test: Dispense exact denomination amounts."""
        atm = ATMDispenser({500: 10, 200: 10, 100: 10})
        
        result = atm.dispense(500)
        self.assertEqual(result, {500: 1})
        
        result = atm.dispense(200)
        self.assertEqual(result, {200: 1})
    
    def test_zero_amount(self):
        """Test: Reject zero amount."""
        atm = ATMDispenser({500: 10, 200: 10})
        
        with self.assertRaises(ValueError) as context:
            atm.dispense(0)
        self.assertIn("must be positive", str(context.exception))
    
    def test_negative_amount(self):
        """Test: Reject negative amount."""
        atm = ATMDispenser({500: 10, 200: 10})
        
        with self.assertRaises(ValueError) as context:
            atm.dispense(-100)
        self.assertIn("must be positive", str(context.exception))
    
    def test_reload_cassette(self):
        """Test: Reload cassette functionality."""
        atm = ATMDispenser({500: 5, 200: 10})
        
        atm.reload_cassette(500, 5)
        self.assertEqual(atm.get_cassette_status(), {500: 10, 200: 10})
        
        atm.reload_cassette(100, 20)
        self.assertEqual(atm.get_cassette_status(), {500: 10, 200: 10, 100: 20})
    
    def test_smallest_denom_changes_after_depletion(self):
        """Test: Smallest denomination detection updates when cassettes deplete."""
        atm = ATMDispenser({500: 10, 200: 10, 100: 10, 50: 20})
        
        # 50 is smallest, 150 should work (100 + 50)
        result = atm.dispense(150)
        self.assertEqual(result, {100: 1, 50: 1})
        
        # After depleting 50s, smallest becomes 100
        atm2 = ATMDispenser({500: 10, 200: 10, 100: 10})
        with self.assertRaises(ValueError):
            atm2.dispense(150)  # Can't make 150 with 100 as smallest
    
    def test_complex_amount_with_multiple_denominations(self):
        """Test: Complex amount requiring multiple denominations."""
        atm = ATMDispenser({500: 20, 200: 20, 100: 20, 50: 20})
        
        result = atm.dispense(1850)
        # 1850 = 3x500 + 1x200 + 1x100 + 1x50
        self.assertEqual(result, {500: 3, 200: 1, 100: 1, 50: 1})
        self.assertEqual(atm.get_cassette_status(), {500: 17, 200: 19, 100: 19, 50: 19})


if __name__ == "__main__":
    unittest.main()
