import unittest

from opendbc.car import gen_empty_fingerprint, structs
from opendbc.car.byd.interface import KOMMU_CONTROL_PROFILES, CarInterface as BydCarInterface
from opendbc.car.byd.kommu.cam_lka import CarState as BydCamLkaCarState
from opendbc.car.byd.kommu.cam_lka_controller import CarController as BydCamLkaController
from opendbc.car.byd.kommu.mpc_lka import CarState as BydMpcLkaCarState
from opendbc.car.byd.kommu.mpc_lka_controller import CarController as BydMpcLkaController
from opendbc.car.byd.values import BYD_OP_LONG_PLATFORMS, CAR, KommuACCMode
from opendbc.car.car_helpers import interfaces
from opendbc.car.kommu_no_output import NoOutputCarController
from opendbc.car.values import PLATFORMS


KOMMU_NEW_PLATFORMS = (
  "PROTON_S70", "PROTON_X50", "PROTON_X70", "PROTON_X90",
  "PERODUA_ALZA", "PERODUA_ATIVA", "PERODUA_MYVI", "TOYOTA_VIOS",
  "BYD_M6", "BYD_SONG_PLUS_DMI_21", "BYD_SEAL", "BYD_SEALION7", "BYD_SEAL6", "BYD_SHARK",
  "CHERY_JAECOO_J7_PHEV", "CHERY_JAECOO_J7_PETROL", "CHERY_TIGGO_8_PRO_2025",
  "CHERY_TIGGO_8_PRO_2022_2024", "CHERY_OMODA_5", "CHERY_ICAUR_03", "PERODUA_QVE",
)


class TestKommuNoOutput(unittest.TestCase):
  def test_seal6_legacy_profile_is_dormant_under_no_output(self):
    profile = KOMMU_CONTROL_PROFILES[CAR.BYD_SEAL6]
    self.assertIs(profile.state_class, BydCamLkaCarState)
    self.assertIs(profile.candidate_controller_class, BydCamLkaController)
    self.assertIs(profile.acc_mode, KommuACCMode.OPENPILOT_LONGITUDINAL)
    self.assertEqual(
      profile.candidate_controller_source,
      "legacy:origin/byd_sng_ka2:opendbc/car/byd/cam_lka/carcontroller.py",
    )
    self.assertEqual(set(BYD_OP_LONG_PLATFORMS), {CAR.BYD_M6, CAR.BYD_SEAL6})

    cp = BydCarInterface.get_params(CAR.BYD_SEAL6, gen_empty_fingerprint(), [], False, False, False)
    self.assertTrue(cp.dashcamOnly)
    self.assertFalse(cp.openpilotLongitudinalControl)
    self.assertEqual(cp.safetyConfigs[0].safetyModel, structs.CarParams.SafetyModel.noOutput)
    candidate_controller = profile.candidate_controller_class({}, cp)
    self.assertIsInstance(candidate_controller, BydCamLkaController)

    interface = BydCarInterface(cp)
    self.assertIs(interface.CS.__class__, BydCamLkaCarState)
    self.assertIs(interface.CC.__class__, NoOutputCarController)
    self.assertIs(interface._kommu_candidate_controller, BydCamLkaController)
    self.assertIsNot(interface.CC, candidate_controller)

    control = structs.CarControl.new_message()
    control.latActive = True
    control.longActive = True
    _, can_sends = interface.apply(control, now_nanos=0)
    self.assertEqual(can_sends, [])

  def test_song_plus_mpc_candidate_stays_dormant(self):
    profile = KOMMU_CONTROL_PROFILES[CAR.BYD_SONG_PLUS_DMI_21]
    self.assertIs(profile.state_class, BydMpcLkaCarState)
    self.assertIs(profile.candidate_controller_class, BydMpcLkaController)
    self.assertIs(profile.acc_mode, KommuACCMode.STOCK_ACC)
    cp = BydCarInterface.get_params(CAR.BYD_SONG_PLUS_DMI_21, gen_empty_fingerprint(), [], False, False, False)
    self.assertTrue(cp.dashcamOnly)
    self.assertFalse(cp.openpilotLongitudinalControl)
    self.assertEqual(cp.safetyConfigs[0].safetyModel, structs.CarParams.SafetyModel.noOutput)
    candidate_controller = profile.candidate_controller_class({}, cp)
    self.assertIsInstance(candidate_controller, BydMpcLkaController)
    interface = BydCarInterface(cp)
    self.assertIs(interface.CC.__class__, NoOutputCarController)
    self.assertIsNot(interface.CC, candidate_controller)
    control = structs.CarControl.new_message()
    control.latActive = True
    control.longActive = True
    _, can_sends = interface.apply(control, now_nanos=0)
    self.assertEqual(can_sends, [])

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
