#include "ProfileRegistry.h"

#include "esp32_profile.h"
#include "esp32s3_profile.h"

const PinCatalogProfile& activePinProfile() {
#if CONFIG_IDF_TARGET_ESP32
  return esp32Profile();
#elif CONFIG_IDF_TARGET_ESP32S3
  return esp32s3Profile();
#else
#error "Add a pin catalog for this firmware target"
#endif
}
