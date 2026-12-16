#include "ProfileRegistry.h"

#include "esp32s3_profile.h"

#if !CONFIG_IDF_TARGET_ESP32S3
#error "Pinball CTL firmware requires ESP32-S3"
#endif

const PinCatalogProfile& activePinProfile() {
  return esp32s3Profile();
}
