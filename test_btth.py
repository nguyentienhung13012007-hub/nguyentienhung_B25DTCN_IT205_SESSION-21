import unittest

from btth import calculate_energy_financials


class TestEnergyFinancials(unittest.TestCase):

    def test_no_discount_under_50k(self):
        """Trường hợp 1: Tổng điện < 50,000 kWh -> Chiết khấu 0%."""
        mock_devices = [
            {"old_index": 1000, "new_index": 5000}, 
            {"old_index": 2000, "new_index": 7000}, 
        ]
        total_con, discount, total_money = calculate_energy_financials(mock_devices)

        self.assertEqual(total_con, 9000)
        self.assertEqual(discount, 0)
        self.assertEqual(
            total_money, 9000 * 3000
        )  

    def test_discount_at_exact_50k(self):
        """Trường hợp 2: Tổng điện đạt chính xác mốc biên 50,000 kWh -> Chiết

        khấu 3%.
        """
        mock_devices = [
            {"old_index": 0, "new_index": 50000}
        ]   

        total_con, discount, total_money = calculate_energy_financials(mock_devices)

        expected_money = (50000 * 3000) * (1 - 0.03)   

        self.assertEqual(total_con, 50000)
        self.assertEqual(discount, 3)
        self.assertEqual(total_money, expected_money)   

    def test_discount_above_50k(self):
        """Trường hợp 3: Tổng điện vượt mốc 50,000 kWh -> Chiết khấu mạnh 3%."""
        mock_devices = [
            {"old_index": 1200, "new_index": 45200},   
            {"old_index": 2300, "new_index": 12300},   
        ]   

        total_con, discount, total_money = calculate_energy_financials(mock_devices)

        expected_money = (54000 * 3000) * (1 - 0.03)    

        self.assertEqual(total_con, 54000)
        self.assertEqual(discount, 3)
        self.assertEqual(total_money, expected_money)   


if __name__ == "__main__":
    unittest.main()