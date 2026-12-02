#ifndef PINBALLCTL_SHARED_I2C_H
#define PINBALLCTL_SHARED_I2C_H

#include <Wire.h>

namespace shared_i2c {

inline bool begin(int sda, int scl) {
  static int current_sda = -1;
  static int current_scl = -1;
  if (current_sda == sda && current_scl == scl) return true;
  if (current_sda >= 0 && !Wire.end()) return false;
  current_sda = current_scl = -1;
  if (!Wire.begin(sda, scl, 100000)) return false;
  current_sda = sda;
  current_scl = scl;
  return true;
}

}  // namespace shared_i2c
#endif
