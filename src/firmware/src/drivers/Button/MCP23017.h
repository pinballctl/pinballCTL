#ifndef PINBALLCTL_BUTTON_MCP23017_H
#define PINBALLCTL_BUTTON_MCP23017_H

#include <Arduino.h>

namespace mcp23017 {

#if CONFIG_IDF_TARGET_ESP32S3
constexpr bool kSupported = true;
#else
constexpr bool kSupported = false;
#endif
constexpr int kSda = 12;
constexpr int kScl = 13;
constexpr uint8_t kAddress = 0x20;
constexpr const char* kBoard = "EXP_I2C0_ADDR20";
constexpr const char* kType = "MCP23017";

constexpr bool validChannel(int channel) {
  return channel >= 0 && channel < 16 && channel != 7 && channel != 15;
}

void configure(uint16_t mask, uint16_t pullups);
bool enabled();
inline bool usesPin(int pin) { return enabled() && (pin == kSda || pin == kScl); }
void service(unsigned long now);
int level(int channel);

}  // namespace mcp23017
#endif
