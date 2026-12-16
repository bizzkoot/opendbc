from enum import IntFlag

from opendbc.car import Bus, CarSpecs, PlatformConfig, Platforms
from opendbc.car.docs_definitions import CarDocs, SupportType


class CANBUS:
  main_bus = 0
  cam_bus = 2


class DNGAFlags(IntFlag):
  HYBRID = 1
  SNG = 2


class CAR(Platforms):
  PERODUA_ALZA = PlatformConfig(
    [CarDocs("Perodua Alza 2022-26", "All", support_type=SupportType.REVIEW),
     CarDocs("Toyota Veloz 2022-26", "All", support_type=SupportType.REVIEW)],
    CarSpecs(wheelbase=2.750, steerRatio=17.0), {Bus.pt: "dnga_general_pt"}, flags=DNGAFlags.SNG,
  )
  PERODUA_ATIVA = PlatformConfig(
    [CarDocs("Perodua Ativa 2021-26", "All", support_type=SupportType.REVIEW),
     CarDocs("Perodua Ativa Hybrid 2022", "All", support_type=SupportType.REVIEW),
     CarDocs("Toyota Raize 2021-26", "All", support_type=SupportType.REVIEW)],
    CarSpecs(wheelbase=2.525, steerRatio=17.0), {Bus.pt: "dnga_general_pt"},
  )
  PERODUA_MYVI = PlatformConfig(
    [CarDocs("Perodua Myvi 2022-26", "All", support_type=SupportType.REVIEW)],
    CarSpecs(wheelbase=2.500, steerRatio=17.4), {Bus.pt: "dnga_general_pt"},
  )
  TOYOTA_VIOS = PlatformConfig(
    [CarDocs("Toyota Vios 2023-26", "All", support_type=SupportType.REVIEW)],
    CarSpecs(wheelbase=2.620, steerRatio=17.0), {Bus.pt: "dnga_general_pt"}, flags=DNGAFlags.SNG,
  )


SNG_CAR = (CAR.PERODUA_ALZA, CAR.TOYOTA_VIOS)
HYBRID_CAR = ()
DBC = CAR.create_dbc_map()
