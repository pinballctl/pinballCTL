#include "esp32_profile.h"

namespace {
constexpr PinEntry kEsp32WroomPins[] = {
    {"MAIN", "GPIO", "0", "BOOT_STRAP", "Boot strapping pin", 0, false},
    {"MAIN", "GPIO", "1", "UART_CONSOLE", "Serial programming and bridge", 1, false},
    {"MAIN", "GPIO", "2", "BOOT_STRAP", "Boot strapping pin", 2, false},
    {"MAIN", "GPIO", "3", "UART_CONSOLE", "Serial programming and bridge", 3, false},
    {"MAIN", "GPIO", "4", "GPIO_FREE", "General-purpose GPIO", 4, true},
    {"MAIN", "GPIO", "5", "BOOT_STRAP", "Boot strapping pin", 5, false},
    {"MAIN", "GPIO", "12", "BOOT_STRAP", "Boot strapping pin", 12, false},
    {"MAIN", "GPIO", "13", "GPIO_FREE", "General-purpose GPIO", 13, true},
    {"MAIN", "GPIO", "14", "GPIO_FREE", "General-purpose GPIO", 14, true},
    {"MAIN", "GPIO", "15", "BOOT_STRAP", "Boot strapping pin", 15, false},
    {"MAIN", "GPIO", "16", "GPIO_FREE", "General-purpose GPIO", 16, true},
    {"MAIN", "GPIO", "17", "GPIO_FREE", "General-purpose GPIO", 17, true},
    {"MAIN", "GPIO", "18", "GPIO_FREE", "General-purpose GPIO", 18, true},
    {"MAIN", "GPIO", "19", "GPIO_FREE", "General-purpose GPIO", 19, true},
    {"MAIN", "GPIO", "21", "GPIO_FREE", "General-purpose GPIO", 21, true},
    {"MAIN", "GPIO", "22", "GPIO_FREE", "General-purpose GPIO", 22, true},
    {"MAIN", "GPIO", "23", "GPIO_FREE", "General-purpose GPIO", 23, true},
    {"MAIN", "GPIO", "25", "GPIO_FREE", "General-purpose GPIO", 25, true},
    {"MAIN", "GPIO", "26", "GPIO_FREE", "General-purpose GPIO", 26, true},
    {"MAIN", "GPIO", "27", "GPIO_FREE", "General-purpose GPIO", 27, true},
    {"MAIN", "GPIO", "32", "GPIO_FREE", "General-purpose GPIO", 32, true},
    {"MAIN", "GPIO", "33", "GPIO_FREE", "General-purpose GPIO", 33, true},
    {"MAIN", "GPIO", "34", "GPIO_LIMITED", "Input only, requires an external pull resistor", 34, false},
    {"MAIN", "GPIO", "35", "GPIO_LIMITED", "Input only, requires an external pull resistor", 35, false},
    {"MAIN", "GPIO", "36", "GPIO_LIMITED", "Input only, requires an external pull resistor", 36, false},
    {"MAIN", "GPIO", "39", "GPIO_LIMITED", "Input only, requires an external pull resistor", 39, false},
};

constexpr PinCatalogProfile kEsp32WroomProfile = {
    "esp32-wroom-32", "esp32", kEsp32WroomPins,
    sizeof(kEsp32WroomPins) / sizeof(kEsp32WroomPins[0]),
};
}  // namespace

const PinCatalogProfile& esp32Profile() {
  return kEsp32WroomProfile;
}
