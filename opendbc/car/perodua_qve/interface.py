from opendbc.car import structs
from opendbc.car.interfaces import CarInterfaceBase
from opendbc.car.kommu_no_output import NoOutputCarController, set_no_output_params
from opendbc.car.perodua_qve.carstate import CarState


class CarInterface(CarInterfaceBase):
  CarState = CarState
  CarController = NoOutputCarController

  @staticmethod
  def _get_params(ret: structs.CarParams, candidate, fingerprint, car_fw, alpha_long, is_release, docs):
    del candidate, fingerprint, car_fw, alpha_long, is_release, docs
    return set_no_output_params(ret, "perodua_qve")
