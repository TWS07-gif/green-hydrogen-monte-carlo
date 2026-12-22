import math
import unittest
from model import (Offtake, hydrogen_output, floor_price, difference_amount,
                   annual_scenario, compare_base, pv, HHV_KWH_PER_KG)


class TestContractCore(unittest.TestCase):
    def test_mass_conversion(self):
        kg, hhv = hydrogen_output(1, 50)
        self.assertEqual(kg, 20)
        self.assertAlmostEqual(hhv, 20 * HHV_KWH_PER_KG / 1000)

    def test_floor_fuel_feedstock(self):
        self.assertEqual(floor_price(241, 80, "fuel"), 80)
        self.assertEqual(floor_price(241, 80, "feedstock"), 96)

    def test_negative_gas_zero(self):
        self.assertEqual(floor_price(241, -10, "feedstock"), 0)

    def test_floor_capped(self):
        self.assertEqual(floor_price(241, 300, "feedstock"), 241)

    def test_sold_price_above_floor(self):
        self.assertEqual(difference_amount(241, 40, [Offtake(100, 52, True)])["difference_amount_gbp"], 18900)

    def test_qualifying_below_floor(self):
        self.assertEqual(difference_amount(241, 80, [Offtake(100, 52, True)])["difference_amount_gbp"], 16100)

    def test_nonqualifying_no_subsidy(self):
        r = difference_amount(241, 40, [Offtake(100, 52, False)])
        self.assertEqual(r["difference_amount_gbp"], 0)
        self.assertEqual(r["nonqualifying_reference_gbp_per_mwh_hhv"], 241)

    def test_clawback_both_groups(self):
        r = difference_amount(241, 40, [Offtake(100, 280, True), Offtake(50, 300, False)])
        self.assertEqual(r["difference_amount_gbp"], -6850)

    def test_weighted_reference(self):
        r = difference_amount(241, 80, [Offtake(100, 60, True), Offtake(300, 100, True, "feedstock")])
        self.assertEqual(r["qualifying_reference_gbp_per_mwh_hhv"], 95)
        self.assertEqual(r["difference_amount_gbp"], (241 - 95) * 400)

    def test_offsets_between_groups(self):
        r = difference_amount(241, 40, [Offtake(100, 52, True), Offtake(50, 300, False)])
        self.assertEqual(r["difference_amount_gbp"], 15950)

    def test_zero_volumes(self):
        r = difference_amount(241, 40, [])
        self.assertEqual(r["difference_amount_gbp"], 0)
        self.assertIsNone(r["qualifying_reference_gbp_per_mwh_hhv"])

    def test_bad_volume(self):
        with self.assertRaises(ValueError):
            difference_amount(241, 40, [Offtake(-1, 52, True)])

    def test_bad_fraction(self):
        with self.assertRaises(ValueError):
            annual_scenario(sold_fraction=1.1)

    def test_bad_units_input(self):
        with self.assertRaises(ValueError):
            hydrogen_output(1, 0)

    def test_nan(self):
        with self.assertRaises(ValueError):
            difference_amount(math.nan, 40, [])

    def test_base_energy(self):
        r = annual_scenario()
        self.assertEqual(r["electricity_input_mwh"], 41610000)
        self.assertEqual(r["hydrogen_produced_kg"], 832200000)
        self.assertAlmostEqual(r["qualifying_mwh_hhv"], 24584575)

    def test_reconciliation(self):
        r = annual_scenario()
        self.assertAlmostEqual(r["hydrogen_sold_mwh_hhv"], r["qualifying_mwh_hhv"] + r["nonqualifying_mwh_hhv"])

    def test_no_sale_no_difference(self):
        self.assertEqual(annual_scenario(sold_fraction=0)["annual_difference_amount_gbp"], 0)

    def test_comparison(self):
        values = compare_base()
        self.assertAlmostEqual(values[0][1], 381262388.93108034, places=4)
        self.assertAlmostEqual(values[1][1], 300350037.5023733, places=4)
        self.assertAlmostEqual(values[2][1], 4646484675, places=2)
        self.assertAlmostEqual(values[2][2], 53317567961.46, places=2)

    def test_pv_sign_and_one_period(self):
        self.assertAlmostEqual(pv(-100, escalation=0, discount=.05, years=1), -100/1.05)


if __name__ == "__main__":
    unittest.main()
