from opendbc.car import get_safety_config, structs
from opendbc.car.interfaces import CarInterfaceBase
from opendbc.car.byd.carcontroller import CarController
from opendbc.car.byd.carstate import CarState
from opendbc.car.byd.kommu.cam_lka import CarState as KommuCamLkaCarState
from opendbc.car.byd.kommu.mpc_lka import CarState as KommuMpcLkaCarState
from opendbc.car.kommu_no_output import NoOutputCarController, set_no_output_params
from opendbc.car.byd.values import CAR

KOMMU_CARS = (
  CAR.BYD_M6,
  CAR.BYD_SONG_PLUS_DMI_21,
  CAR.BYD_SEAL,
  CAR.BYD_SEALION7,
  CAR.BYD_SEAL6,
  CAR.BYD_SHARK,
)


class CarInterface(CarInterfaceBase):
  CarState = CarState
  CarController = CarController

  @staticmethod
  def _get_params(ret: structs.CarParams, candidate, fingerprint, car_fw, alpha_long, is_release, docs) -> structs.CarParams:
    if candidate in KOMMU_CARS:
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
    if CP.carFingerprint in KOMMU_CARS:
      self.CarState = KommuMpcLkaCarState if CP.carFingerprint == CAR.BYD_SONG_PLUS_DMI_21 else KommuCamLkaCarState
      self.CarController = NoOutputCarController
    super().__init__(CP)
