#include "drivers/Button/MCP23017.h"

#include "hardware/SharedI2c.h"
#include "safety/CoilSafety.h"

namespace mcp23017 {
namespace {
constexpr uint8_t kIodirA = 0x00;
constexpr uint8_t kIocon = 0x0A;
constexpr uint8_t kPolarityA = 0x02;
constexpr uint8_t kOutputLatchA = 0x14;
constexpr uint16_t kInputDirections = 0x7F7F;
constexpr uint8_t kGppuA = 0x0C;
constexpr uint8_t kGpioA = 0x12;
constexpr unsigned long kPollMs = 5;
constexpr unsigned long kRetryMs = 100;

uint16_t mapped = 0;
uint16_t pullups = 0;
uint16_t sample = 0;
bool configured = false;
bool ready = false;
unsigned long next_poll = 0;
bool scheduled = false;

bool writePair(uint8_t reg, uint16_t value) {
  Wire.beginTransmission(kAddress);
  Wire.write(reg);
  Wire.write(static_cast<uint8_t>(value));
  Wire.write(static_cast<uint8_t>(value >> 8));
  return Wire.endTransmission() == 0;
}

bool readPair(uint8_t reg, uint16_t& value) {
  Wire.beginTransmission(kAddress);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0 ||
      Wire.requestFrom(kAddress, static_cast<uint8_t>(2)) != 2) return false;
  const int a = Wire.read();
  const int b = Wire.read();
  if (a < 0 || b < 0) return false;
  value = static_cast<uint16_t>(a | (b << 8));
  return true;
}
}  // namespace

void configure(uint16_t mask, uint16_t new_pullups) {
  if (mapped == mask && pullups == new_pullups) return;
  mapped = mask;
  pullups = new_pullups;
  ready = configured = scheduled = false;
}

bool enabled() { return mapped != 0; }

void service(unsigned long now) {
  if (!enabled() || (scheduled && static_cast<long>(now - next_poll) < 0)) return;
  scheduled = true;
  next_poll = now + kRetryMs;
  ready = false;
  if (!coil_safety::claimPeripheral(kSda) || !coil_safety::claimPeripheral(kScl) ||
      !shared_i2c::begin(kSda, kScl)) {
    configured = false;
    return;
  }

  const uint16_t previous_timeout = Wire.getTimeOut();
  Wire.setTimeOut(3);
  // Keep the unconnected GPA7/GPB7 at a fixed low level per Microchip's
  // input erratum. The other fourteen ports are input-only.
  if (!configured) {
    configured = writePair(kIocon, 0) && writePair(kOutputLatchA, 0) &&
                 writePair(kIodirA, kInputDirections) && writePair(kPolarityA, 0) &&
                 writePair(kGppuA, pullups);
  }
  // A brownout can reset the port directions without making it NACK.
  // Do not deliver a sample until the configuration has been restored.
  uint16_t directions = 0;
  ready = configured && readPair(kIodirA, directions) && directions == kInputDirections &&
          readPair(kGpioA, sample);
  configured = ready;
  Wire.setTimeOut(previous_timeout);
  if (ready) next_poll = now + kPollMs;
}

int level(int channel) {
  if (!ready || !validChannel(channel) || !(mapped & (1U << channel))) return -1;
  return (sample >> channel) & 1U;
}

}  // namespace mcp23017
