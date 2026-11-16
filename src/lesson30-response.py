"""
Module to calculate pi to the 5th digit.
"""


def calculate_pi_to_5th_digit():
    """
    Calculate pi to the 5th digit using the Bailey–Borwein–Plouffe formula
    or a simple approximation method.

    Returns:
        float: Pi calculated to approximately 5 decimal places (3.14159)
    """
    # Using the Machin formula: pi/4 = 4*arctan(1/5) - arctan(1/239)
    # This converges quickly and gives us good precision

    def arctan(x, num_terms=100):
        """
        Calculate arctan(x) using Taylor series expansion.

        Args:
            x (float): Input value
            num_terms (int): Number of terms in the series

        Returns:
            float: Approximation of arctan(x)
        """
        power = x
        result = power
        for n in range(1, num_terms):
            power *= -x * x
            result += power / (2 * n + 1)
        return result

    # Machin's formula: pi = 16*arctan(1/5) - 4*arctan(1/239)
    pi = 4 * (4 * arctan(1 / 5, 100) - arctan(1 / 239, 100))

    return pi


def calculate_pi_simple():
    """
    Calculate pi using a simpler method (Leibniz formula approximation).
    This is less efficient but demonstrates the concept.

    Returns:
        float: Approximation of pi
    """
    # Using Leibniz formula: pi/4 = 1 - 1/3 + 1/5 - 1/7 + 1/9 - ...
    pi_over_4 = 0
    for n in range(10000):
        pi_over_4 += ((-1) ** n) / (2 * n + 1)

    return pi_over_4 * 4


if __name__ == "__main__":
    # Calculate pi using Machin's formula
    pi_machin = calculate_pi_to_5th_digit()
    print(f"Pi (Machin's formula): {pi_machin}")
    print(f"Pi to 5th digit: {pi_machin:.5f}")

    # Calculate pi using Leibniz formula
    pi_leibniz = calculate_pi_simple()
    print(f"\nPi (Leibniz formula): {pi_leibniz}")
    print(f"Pi to 5th digit: {pi_leibniz:.5f}")

    # Actual value of pi for comparison
    print("\nActual pi value: 3.14159265358979...")
