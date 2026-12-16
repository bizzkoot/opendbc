import math
from enum import Enum

from opendbc.car import Bus, CarSpecs, PlatformConfig, Platforms
from opendbc.car.docs_definitions import CarDocs, CarFootnote, Column


# Parser bus assignments; no transmit controller is included in this port.
class CANBUS:
  main_bus = 0
  cam_bus = 2
  tiggo22_cam_bus = 1  # Tiggo 8 Pro 2022-24: HUD on bus 1
  tiggo22_lk_bus = 2


# --- CarState ---
GEAR_MAP = {1: "P", 2: "R", 3: "N", 4: "D"}
OMODA_GEAR_MAP = {0xB: "D", 0xC: "N", 0xD: "R", 0xE: "P"}
# iCaur 0x315 gear nibble: P=11 D=1 N=10 R=9
ICAUR_GEAR_MAP = {11: "P", 1: "D", 10: "N", 9: "R"}
# iCaur 0x245 blinker nibble
ICAUR_BLINKER_LEFT = (4, 6)
ICAUR_BLINKER_RIGHT = (8, 9)
# HUD FOLLOW_DISTANCE: raw 1 = 1-bar (closest) … raw 5 = 5-bar (farthest); 0/6/7 unknown.
FOLLOW_RAW_TO_PERSONALITY = {1: 0, 2: 0, 3: 1, 4: 2, 5: 2}
STEER_RELATED_INTERVENTION_RAW_MIN = 36000
# Jaecoo only: STEER_RELATED status when raw>=36000 (decoded with STEERING_ANGLE factor/offset).
# iCaur must not use this — 0xC4 STEERING_ANGLE is real road angle there.
STEER_RELATED_INTERVENTION_DEG_MIN = 36000 * 0.06 - 1966

PT_PARSER_MSGS = [
  ("WHEELSPEED_1", 50), ("WHEELSPEED_2", 50), ("EPS", 100), ("GAS", 100),
  ("TRANSMISSION", 100), ("BRAKE_PEDAL", 50), ("STALK", 50), ("PCM_BUTTONS", 20),
  ("ADAS_RELATED", 100), ("SPEED_RELATED", 50), ("STEER_RELATED", 100),
  ("SEATBELT_287", 50), ("SEATBELT_430", 50), ("BCM_STAT_412", math.nan),
  ("BCM_STAT_465", math.nan), ("LKAS_INFO", 50),
]
# Jaecoo J7 petrol: same PT signals as the PHEV, except gear and brake are the
# Omoda messages (0x300 / 0x2E9). The PHEV 0x10D / 0x29A frames are not on this car.
J7_PETROL_PT_PARSER_MSGS = [
  ("WHEELSPEED_1", 50), ("WHEELSPEED_2", 50), ("EPS", 100), ("GAS", 100),
  ("OMODA_TRANSMISSION", 100), ("OMODA_BRAKE", 50), ("STALK", 50), ("PCM_BUTTONS", 20),
  ("ADAS_RELATED", 100), ("SPEED_RELATED", 50), ("STEER_RELATED", 100),
  ("SEATBELT_287", 50), ("SEATBELT_430", 50), ("BCM_STAT_412", math.nan),
  ("BCM_STAT_465", math.nan), ("LKAS_INFO", 50),
]
CAM_PARSER_MSGS = [("HUD", 20), ("LANE_KEEP", 50), ("ACC_UNCERTAIN", 20)]
# iCaur PT: only bus-0 signals CarState reads. Do NOT require HUD/LANE_KEEP on PT —
# Parse camera ADAS messages on their observed receive bus.
ICAUR_PT_PARSER_MSGS = [
  ("ICAUR_WHEELSPEED_A", 50), ("ICAUR_WHEELSPEED_B", 50),
  ("ICAUR_BRAKE", 50), ("ICAUR_GAS", 50),
  ("STEER_RELATED", 100),
  ("ICAUR_STALK", 50), ("ICAUR_TRANSMISSION", 100),
]
ICAUR_CAM_PARSER_MSGS = [("HUD", 20), ("LANE_KEEP", 50), ("ACC_UNCERTAIN", 20)]
# iCaur03 pedal decode:
# - BRAKE: 0x132 start bit 31 (8-bit); DBC scale 0.01 → raw 100 = 1.0
# - GAS:   0x14A start bit 23 (12-bit); DBC (0.001,-2) → (raw-2000)/1000; idle 2000→0, 3000→1
ICAUR_BRAKE_PRESSED = 0.05  # scaled 0..1
ICAUR_GAS_PRESSED = 0.05
OMODA_PT_PARSER_MSGS = [
  ("WHEELSPEED_1", 50), ("WHEELSPEED_2", 50), ("EPS", 100), ("GAS", 100),
  ("STALK", 50), ("PCM_BUTTONS", 20),
  ("ADAS_RELATED", 100), ("SPEED_RELATED", 50), ("STEER_RELATED", 100),
  ("SEATBELT_287", 50), ("SEATBELT_430", 50), ("BCM_STAT_412", math.nan),
  ("BCM_STAT_465", math.nan), ("LKAS_INFO", 50),
  ("OMODA_TRANSMISSION", 100), ("OMODA_BRAKE", 50), ("HUD", 20),
]
# Tiggo 8 Pro 2022-24: STEER_RELATED steer (not EPS), Omoda brake/trans, LKAS_INFO on PT.
# HUD is on bus 1; 0x220 TIGGO22_LANE_KEEP is on bus 2. ACC_UNCERTAIN is intentionally excluded.
TIGGO22_PT_PARSER_MSGS = [
  ("WHEELSPEED_1", 50), ("WHEELSPEED_2", 50),
  ("STEER_RELATED", 100), ("GAS", 100),
  ("OMODA_BRAKE", 50), ("OMODA_TRANSMISSION", 100),
  ("STALK", 50), ("PCM_BUTTONS", 20),
  ("SPEED_RELATED", 50),
  ("SEATBELT_287", 50), ("SEATBELT_430", 50),
  ("BCM_STAT_412", math.nan), ("LKAS_INFO", 50), ("LKA_STATUS", 20), ("TIGGO8PRO_2022_METER", 20),
]
# Tiggo 8 Pro 2022-24: do not decode HUD (Jaecoo layout does not match bus-1 0x387).
TIGGO22_CAM_PARSER_MSGS = []
TIGGO22_LK_PARSER_MSGS = [("TIGGO22_LANE_KEEP", 50), ("STEER_STATUS", 20)]
TIGGO22_LK_PARSER_BYPASS = (0x220, 0x307)  # ignore counter + checksum on stock 0x220 / 0x307

# Omoda 5: 0x2E9 byte 2 is multiplexed — raw 1..5 are message variants, not pedal.
OMODA_BRAKE_PRESSURE_RAW_MAX = 0x35
OMODA_BRAKE_PRESSURE_RAW_MIN = 5

# Thresholds consumed by read-only iCaur state parsing.
ICAUR_STEERING_PRESSED_TORQUE = 7
ICAUR_STEERING_PRESSED_MIN_COUNT = 0
OMODA_CAM_PARSER_MSGS = [("STEER_STATUS", 20), ("LANE_KEEP", 50), ("ACC_UNCERTAIN", 20)]


# --- Docs / platform ---
class Footnote(Enum):
  J7_NOTE = CarFootnote(
    "Support: under validation on chery_general_pt.dbc (Jaecoo J7 PHEV).",
    Column.LONGITUDINAL,
  )
  J7_PETROL_NOTE = CarFootnote(
    "Support: under validation on chery_general_pt.dbc (Jaecoo J7 petrol). Gear and brake use the Omoda messages.",
    Column.LONGITUDINAL,
  )


class CAR(Platforms):
  CHERY_JAECOO_J7_PHEV = PlatformConfig(
    [CarDocs(
      "Jaecoo J7 PHEV 2024-26", "ALL",
      footnotes=[Footnote.J7_NOTE],
    )],
    CarSpecs(wheelbase=2.67, steerRatio=16.0),
    {Bus.pt: "chery_general_pt"},
  )
  CHERY_JAECOO_J7_PETROL = PlatformConfig(
    [CarDocs(
      "Jaecoo J7 Petrol 2024-26", "ALL",
      footnotes=[Footnote.J7_PETROL_NOTE],
    )],
    CarSpecs(wheelbase=2.67, steerRatio=16.0),
    {Bus.pt: "chery_general_pt"},
  )
  CHERY_TIGGO_8_PRO_2025 = PlatformConfig(
    [CarDocs(
      "Chery Tiggo 8 Pro 2025-26", "ALL",
      footnotes=[Footnote.J7_NOTE],
    )],
    CarSpecs(wheelbase=2.67, steerRatio=16.0),
    {Bus.pt: "chery_general_pt"},
  )
  CHERY_TIGGO_8_PRO_2022_2024 = PlatformConfig(
    [CarDocs(
      "Chery Tiggo 8 Pro 2022-24", "ALL",
      footnotes=[Footnote.J7_NOTE],
    )],
    CarSpecs(wheelbase=2.67, steerRatio=16.0),
    {Bus.pt: "chery_general_pt"},
  )
  CHERY_OMODA_5 = PlatformConfig(
    [CarDocs(
      "Chery Omoda 5 2022-26", "ALL",
      footnotes=[Footnote.J7_NOTE],
    )],
    CarSpecs(wheelbase=2.63, steerRatio=16.0),
    {Bus.pt: "chery_general_pt"},
  )
  CHERY_ICAUR_03 = PlatformConfig(
    [CarDocs(
      "iCaur 03 2024-26", "ALL",
      footnotes=[Footnote.J7_NOTE],
    )],
    CarSpecs(wheelbase=2.71, steerRatio=16.0),  # steerRatio matches Jaecoo J7  # steerRatio matches Jaecoo J7
    {Bus.pt: "chery_general_pt"},
  )


DBC = CAR.create_dbc_map()
