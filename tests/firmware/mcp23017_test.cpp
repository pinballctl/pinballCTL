#include <cassert>
#include <cstddef>

#include <Wire.h>
#include "drivers/Button/MCP23017.h"

FakeWire Wire;
namespace coil_safety { bool claimPeripheral(int) { return true; } }

int main() {
  using namespace mcp23017;
  Wire.registers[0x12] = 0b110;
  service(0);
  assert(Wire.transactions == 0);
  configure(0x0107, 0x0107);
  service(0);
  assert(usesPin(12) && usesPin(13) && !usesPin(16));
  assert(Wire.registers[0] == 0x7F && Wire.registers[1] == 0x7F);
  assert(Wire.registers[0x0C] == 7 && Wire.registers[0x0D] == 1);
  assert(level(0) == 0 && level(1) == 1 && level(2) == 1 && level(8) == 0);
  assert(level(3) < 0 && level(7) < 0 && level(15) < 0);
  assert(Wire.timeout == 50);

  const unsigned transactions = Wire.transactions;
  service(4);
  assert(Wire.transactions == transactions);
  Wire.online = false;
  service(5);
  assert(level(0) < 0);
  Wire.online = true;
  Wire.registers[0x12] = 0b111;
  service(104);
  assert(level(0) < 0);
  service(105);
  assert(level(0) == 1);

  Wire.registers[0] = 0xFF;  // Reset while the expander still answers.
  service(110);
  assert(level(0) < 0);
  service(210);
  assert(level(0) == 1 && Wire.registers[0] == 0x7F);

  configure(0, 0);
  assert(level(0) < 0 && !usesPin(12));
}
