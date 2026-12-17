from opendbc.car.lateral import AngleSteeringLimits


class KommuCarControllerParams:
  STEER_ANGLE_MAX = 120.0
  ANGLE_RATE_LIMIT_UP = ([0.0, 5.0, 15.0], [6.0, 4.0, 3.0])
  ANGLE_RATE_LIMIT_DOWN = ([0.0, 5.0, 15.0], [8.0, 6.0, 4.0])
  ANGLE_LIMITS = AngleSteeringLimits(STEER_ANGLE_MAX, ANGLE_RATE_LIMIT_UP, ANGLE_RATE_LIMIT_DOWN)
