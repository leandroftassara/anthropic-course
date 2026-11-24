"""
Lesson 30: Calculate Pi to the 5th Digit
This module contains a function to calculate pi using the Bailey–Borwein–Plouffe formula
or other mathematical methods.
"""

from decimal import Decimal, getcontext


def calculate_pi_to_5_digits():
    """
    Calculate pi to the 5th decimal digit using the Machin formula.
    
    The Machin formula: pi/4 = 4*arctan(1/5) - arctan(1/239)
    
    Returns:
        float: Pi calculated to at least 5 decimal places (3.14159...)
    """
    # Set precision high enough to get accurate 5th digit
    getcontext().prec = 50
    
    # Using Machin's formula: pi = 16*arctan(1/5) - 4*arctan(1/239)
    pi = 4 * (4 * arctan_taylor(Decimal(1) / Decimal(5)) - 
              arctan_taylor(Decimal(1) / Decimal(239)))
    
    return float(pi)


def arctan_taylor(x):
    """
    Calculate arctan(x) using Taylor series expansion.
    
    arctan(x) = x - x^3/3 + x^5/5 - x^7/7 + ...
    
    Args:
        x (Decimal): Input value
        
    Returns:
        Decimal: arctan(x) calculated using Taylor series
    """
    getcontext().prec = 50
    power = x
    result = power
    i = 1
    
    # Continue until convergence
    while True:
        power *= -x * x
        term = power / (2 * i + 1)
        
        if abs(term) < Decimal(10) ** -45:
            break
            
        result += term
        i += 1
    
    return result


def calculate_pi_simple():
    """
    Calculate pi using a simpler method (Leibniz formula approximation).
    This is less accurate but demonstrates the concept.
    
    Returns:
        float: Approximate value of pi
    """
    # Using Bailey–Borwein–Plouffe-like series
    pi_approx = Decimal(0)
    getcontext().prec = 50
    
    for k in range(100):
        term = (Decimal(1) / (16 ** k)) * (
            Decimal(4) / (8 * k + 1) -
            Decimal(2) / (8 * k + 4) -
            Decimal(1) / (8 * k + 5) -
            Decimal(1) / (8 * k + 6)
        )
        pi_approx += term
    
    return float(pi_approx)


if __name__ == "__main__":
    # Calculate and display pi to 5 decimal places
    pi_value = calculate_pi_to_5_digits()
    print(f"Pi calculated to 5 decimal places: {pi_value:.5f}")
    print(f"Pi (full precision): {pi_value}")
    
    # Alternative calculation
    pi_simple = calculate_pi_simple()
    print(f"\nAlternative calculation: {pi_simple:.5f}")
    
    # Compare with actual pi value
    import math
    print(f"\nActual math.pi value: {math.pi:.5f}")
    print(f"Difference from math.pi: {abs(pi_value - math.pi):.2e}")
