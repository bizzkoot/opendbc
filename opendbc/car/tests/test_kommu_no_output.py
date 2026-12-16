import unittest

from opendbc.car import gen_empty_fingerprint, structs
from opendbc.car.car_helpers import interfaces
from opendbc.car.values import PLATFORMS


KOMMU_NEW_PLATFORMS = (
  "PROTON_S70", "PROTON_X50", "PROTON_X70", "PROTON_X90",
  "PERODUA_ALZA", "PERODUA_ATIVA", "PERODUA_MYVI", "TOYOTA_VIOS",
  "BYD_M6", "BYD_SONG_PLUS_DMI_21", "BYD_SEAL", "BYD_SEALION7", "BYD_SEAL6", "BYD_SHARK",
  "CHERY_JAECOO_J7_PHEV", "CHERY_JAECOO_J7_PETROL", "CHERY_TIGGO_8_PRO_2025",
  "CHERY_TIGGO_8_PRO_2022_2024", "CHERY_OMODA_5", "CHERY_ICAUR_03", "PERODUA_QVE",
)


class TestKommuNoOutput(unittest.TestCase):
  def test_all_new_platforms_resolve_and_cannot_send(self):
    self.assertEqual(len(KOMMU_NEW_PLATFORMS), 21)
    for candidate in KOMMU_NEW_PLATFORMS:
      with self.subTest(candidate=candidate):
        self.assertIn(candidate, PLATFORMS)
        self.assertIn(candidate, interfaces)

        interface_type = interfaces[candidate]
        cp = interface_type.get_params(candidate, gen_empty_fingerprint(), [], False, False, False)
        self.assertTrue(cp.dashcamOnly)
        self.assertFalse(cp.openpilotLongitudinalControl)
        self.assertEqual(len(cp.safetyConfigs), 1)
        self.assertEqual(cp.safetyConfigs[0].safetyModel, structs.CarParams.SafetyModel.noOutput)

        # Interface construction initializes the configured state parser(s),
        # exercising the selected DBC/message paths without a vehicle log.
        interface = interface_type(cp)
        state = interface.update([])
        self.assertFalse(state.canValid)

        control = structs.CarControl.new_message()
        control.latActive = True
        control.longActive = True
        control.actuators.torque = 0.25
        control.actuators.accel = 0.5
        _, can_sends = interface.apply(control, now_nanos=0)
        self.assertEqual(can_sends, [])


if __name__ == "__main__":
  unittest.main()
