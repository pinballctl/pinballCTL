#pragma once

#include <array>
#include <cstdint>
#include <cstddef>
#include <vector>

class FakeWire {
 public:
  bool online = true;
  unsigned transactions = 0;
  uint16_t timeout = 50;
  std::array<uint8_t, 256> registers{};

  bool begin(int sda, int scl, uint32_t hz) { return sda == 12 && scl == 13 && hz == 100000; }
  bool end() { return true; }
  uint16_t getTimeOut() { return timeout; }
  void setTimeOut(uint16_t value) { timeout = value; }
  void beginTransmission(uint8_t address) {
    device_ = address;
    bytes_.clear();
  }
  void write(uint8_t value) { bytes_.push_back(value); }
  uint8_t endTransmission(bool = true) {
    ++transactions;
    if (!online || device_ != 0x20) return 2;
    register_ = bytes_.front();
    for (std::size_t i = 1; i < bytes_.size(); ++i) registers[register_++] = bytes_[i];
    return 0;
  }
  uint8_t requestFrom(uint8_t address, uint8_t count) {
    return online && address == 0x20 ? count : 0;
  }
  int read() { return registers[register_++]; }

 private:
  uint8_t device_ = 0;
  uint8_t register_ = 0;
  std::vector<uint8_t> bytes_;
};

extern FakeWire Wire;
