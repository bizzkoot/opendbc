from dataclasses import dataclass

from opendbc.car import get_safety_config, structs
from opendbc.car.interfaces import CarInterfaceBase
from opendbc.car.byd.carcontroller import CarController as UpstreamBydCarController
from opendbc.car.byd.carstate import CarState
from opendbc.car.byd.kommu.cam_lka_controller import CarController as KommuCamLkaCarController
from opendbc.car.byd.kommu.cam_lka import CarState as KommuCamLkaCarState
from opendbc.car.byd.kommu.mpc_lka_controller import CarController as KommuMpcLkaCarController
from opendbc.car.byd.kommu.mpc_lka import CarState as KommuMpcLkaCarState
from opendbc.car.kommu_no_output import NoOutputCarController, set_no_output_params
from opendbc.car.byd.values import CAR, KOMMU_ACC_MODES, KommuACCMode

@dataclass(frozen=True)
class KommuBydControlProfile:
  """Legacy behavior selected for offline review; runtime actuation stays disabled."""

  state_class: type
  candidate_controller_class: type | None
  candidate_controller_source: str
  acc_mode: KommuACCMode


# These candidate mappings describe the legacy state/controller/ACC pair for
# downstream offline review. The candidate controller is never installed as
# CarInterface.CarController for a Kommu platform; NoOutputCarController stays
# the only runtime binding until the separate Panda safety phase.
KOMMU_CONTROL_PROFILES = {
  CAR.BYD_M6: KommuBydControlProfile(KommuCamLkaCarState, KommuCamLkaCarController,
                                     "legacy:origin/byd_sng_ka2:opendbc/car/byd/cam_lka/carcontroller.py",
                                     KOMMU_ACC_MODES[CAR.BYD_M6]),
  CAR.BYD_SONG_PLUS_DMI_21: KommuBydControlProfile(
    KommuMpcLkaCarState, KommuMpcLkaCarController,
    "legacy:origin/byd_sng_ka2:opendbc/car/byd/mpc_lka/carcontroller.py",
    KOMMU_ACC_MODES[CAR.BYD_SONG_PLUS_DMI_21],
  ),
  CAR.BYD_SEAL: KommuBydControlProfile(KommuCamLkaCarState, KommuCamLkaCarController,
                                      "legacy:origin/byd_sng_ka2:opendbc/car/byd/cam_lka/carcontroller.py",
                                      KOMMU_ACC_MODES[CAR.BYD_SEAL]),
  CAR.BYD_SEALION7: KommuBydControlProfile(KommuCamLkaCarState, KommuCamLkaCarController,
                                           "legacy:origin/byd_sng_ka2:opendbc/car/byd/cam_lka/carcontroller.py",
                                           KOMMU_ACC_MODES[CAR.BYD_SEALION7]),
  CAR.BYD_SEAL6: KommuBydControlProfile(KommuCamLkaCarState, KommuCamLkaCarController,
                                       "legacy:origin/byd_sng_ka2:opendbc/car/byd/cam_lka/carcontroller.py",
                                       KOMMU_ACC_MODES[CAR.BYD_SEAL6]),
  CAR.BYD_SHARK: KommuBydControlProfile(KommuCamLkaCarState, KommuCamLkaCarController,
                                       "legacy:origin/byd_sng_ka2:opendbc/car/byd/cam_lka/carcontroller.py",
                                       KOMMU_ACC_MODES[CAR.BYD_SHARK]),
}


class CarInterface(CarInterfaceBase):
  CarState = CarState
  CarController = UpstreamBydCarController

  @staticmethod
  def _get_params(ret: structs.CarParams, candidate, fingerprint, car_fw, alpha_long, is_release, docs) -> structs.CarParams:
    if candidate in KOMMU_CONTROL_PROFILES:
      return set_no_output_params(ret, "byd")

    ret.brand = "byd"

    ret.safetyConfigs = [get_safety_config(structs.CarParams.SafetyModel.byd)]

    ret.dashcamOnly = True

    ret.steerControlType = structs.CarParams.SteerControlType.angle
    ret.steerActuatorDelay = 0.2
    ret.steerLimitTimer = 0.4

    ret.radarUnavailable = True
    ret.alphaLongitudinalAvailable = False

    return ret

  def __init__(self, CP: structs.CarParams):
    profile = KOMMU_CONTROL_PROFILES.get(CP.carFingerprint)
    if profile is not None:
      self._kommu_control_profile = profile
      self._kommu_candidate_controller = profile.candidate_controller_class
      self.CarState = profile.state_class
      self.CarController = NoOutputCarController
    super().__init__(CP)
