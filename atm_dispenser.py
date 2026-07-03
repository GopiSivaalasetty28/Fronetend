class ATMDispenser:
    """
    ATM cash dispenser that handles denomination constraints and non-dispensable amounts.
    """
    
    def __init__(self, denominations: dict[int, int]):
        """
        Initialize ATM with denomination cassettes.
        
        Args:
            denominations: Dictionary mapping denomination value to available count
                           e.g., {500: 10, 200: 20, 100: 50, 50: 100}
        """
        self.cassettes = dict(sorted(denominations.items(), reverse=True))
    
    def dispense(self, amount: int) -> dict[int, int]:
        """
        Dispense the requested amount using minimum notes available.
        
        Args:
            amount: The amount to dispense
            
        Returns:
            Dictionary mapping denomination to number of notes dispensed
            
        Raises:
            ValueError: If amount is non-dispensable or insufficient cash
        """
        if amount <= 0:
            raise ValueError("Amount must be positive")
        
        # Validate dispensability using modulo against smallest available denomination
        smallest_denom = self._get_smallest_available_denomination()
        if smallest_denom and amount % smallest_denom != 0:
            raise ValueError(
                f"Amount {amount} is not a multiple of smallest available denomination {smallest_denom}"
            )
        
        # Create snapshot for rollback
        original_cassettes = self.cassettes.copy()
        dispense_result = {}
        remaining_amount = amount
        
        # Greedy algorithm: process denominations from highest to lowest
        for denom, available_count in self.cassettes.items():
            if available_count == 0:
                continue  # Skip empty cassettes
            
            # Calculate maximum notes we can take from this denomination
            max_notes = min(remaining_amount // denom, available_count)
            
            if max_notes > 0:
                dispense_result[denom] = max_notes
                remaining_amount -= max_notes * denom
                self.cassettes[denom] -= max_notes
            
            if remaining_amount == 0:
                break
        
        # Check if we successfully dispensed the full amount
        if remaining_amount != 0:
            # Rollback changes
            self.cassettes = original_cassettes
            raise ValueError(
                f"Amount {amount} cannot be dispensed with available denominations. "
                f"Remaining: {remaining_amount}"
            )
        
        return dispense_result
    
    def _get_smallest_available_denomination(self) -> int | None:
        """Get the smallest denomination with non-zero count."""
        for denom, count in reversed(self.cassettes.items()):
            if count > 0:
                return denom
        return None
    
    def _get_smallest_denomination(self) -> int | None:
        """Get the smallest denomination (even if count is zero)."""
        if not self.cassettes:
            return None
        return min(self.cassettes.keys())
    
    def get_cassette_status(self) -> dict[int, int]:
        """Get current cassette counts."""
        return self.cassettes.copy()
    
    def reload_cassette(self, denomination: int, count: int):
        """Add notes to a specific denomination cassette."""
        if denomination not in self.cassettes:
            self.cassettes[denomination] = 0
        self.cassettes[denomination] += count
        # Re-sort to maintain descending order
        self.cassettes = dict(sorted(self.cassettes.items(), reverse=True))
