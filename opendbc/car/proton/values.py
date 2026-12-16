from dataclasses import dataclass, field

from opendbc.car import Bus, CarSpecs, DbcDict, PlatformConfig, Platforms
from opendbc.car.docs_definitions import CarDocs, SupportType

HUD_MULTIPLIER = 1.025


@dataclass
class ProtonPlatformConfig(PlatformConfig):
  dbc_dict: DbcDict = field(default_factory=lambda: {Bus.pt: "proton_general_pt"})


class CANBUS:
  main_bus = 0
  radar_bus = 1
  cam_bus = 2


class CAR(Platforms):
  PROTON_S70 = ProtonPlatformConfig(
    [CarDocs("Proton S70 2023-26", "All", support_type=SupportType.REVIEW),
     CarDocs("Proton X50 FL 2025-26", "All", support_type=SupportType.REVIEW)],
    CarSpecs(wheelbase=2.627, steerRatio=15.0, centerToFrontRatio=0.44, tireStiffnessFactor=0.7933),
  )
  PROTON_X50 = ProtonPlatformConfig(
    [CarDocs("Proton X50 2020-24", "All", support_type=SupportType.REVIEW)],
    CarSpecs(wheelbase=2.6, steerRatio=15.0, centerToFrontRatio=0.44, tireStiffnessFactor=0.7933),
    dbc_dict={Bus.pt: "proton_general_pt", Bus.radar: "proton_radar"},
  )
  PROTON_X70 = ProtonPlatformConfig(
    [CarDocs("Proton X70 FL 2024-26", "All", support_type=SupportType.REVIEW)],
    CarSpecs(wheelbase=2.67, steerRatio=15.0, centerToFrontRatio=0.44, tireStiffnessFactor=0.7933),
  )
  PROTON_X90 = ProtonPlatformConfig(
    [CarDocs("Proton X90 2023-25", "All", support_type=SupportType.REVIEW)],
    CarSpecs(wheelbase=2.805, steerRatio=15.0, centerToFrontRatio=0.44, tireStiffnessFactor=0.7933),
  )


DBC = CAR.create_dbc_map()
