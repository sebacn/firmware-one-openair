#ifndef _AG_SATELLITES_H_
#define _AG_SATELLITES_H_

#ifdef ESP32

#include <Arduino.h>
#include "AgConfigure.h"
#include "AgValue.h"

// ESP32-S2 has no Bluetooth controller, and NimBLE-Arduino does not build for it.
// Wi-Fi provisioning stays on the captive portal. Satellite scanning is a no-op.
#if !defined(CONFIG_IDF_TARGET_ESP32S2)
#define AG_HAS_BLE 1
#include <NimBLEDevice.h>
#endif

class AgSatellites {
public:
  struct SatelliteData {
    float temp;
    float rhum;
    int rssi;
    uint8_t useCount;
  };

  struct Satellite {
    String id;
    SatelliteData data;
  };

private:
  Satellite _satellites[MAX_SATELLITES];
  Measurements &_measurements;
  Configuration &_config;
#ifdef AG_HAS_BLE
  NimBLEScan *_pScan;
  bool _initialized;

  // NimBLE scan callback class
  class ScanCallbacks : public NimBLEScanCallbacks {
  private:
    AgSatellites *_parent;

  public:
    ScanCallbacks(AgSatellites *parent) : _parent(parent) {}

    void onResult(const NimBLEAdvertisedDevice *advertisedDevice) override {
      if (_parent) {
        _parent->processAdvertisedDevice(advertisedDevice);
      }
    }
  };

  ScanCallbacks *_scanCallbacks;

  // Helper methods
  bool isSatelliteInList(String macAddress);
  void processAdvertisedDevice(const NimBLEAdvertisedDevice *device);
  bool decodeBTHome(const uint8_t *payload, size_t size, SatelliteData &data);
#endif

public:
  AgSatellites(Measurements &measurement, Configuration &config);
  ~AgSatellites();

  bool run();
  Satellite *getSatellites();
};

#endif
#endif // _AG_SATELLITES_H_
