/*
 * LakeWatch firmware for an ESP32 dev board.
 * Arduino IDE expects a sketch folder with the same name: copy this file into a
 * folder called "lakewatch" before opening it.
 * Libraries: OneWire, DallasTemperature.
 * Not yet tested on real hardware.
 */
#include <WiFi.h>
#include <HTTPClient.h>
#include <OneWire.h>
#include <DallasTemperature.h>

// Put your own values in "secrets.h" next to this file (it is git-ignored).
#if __has_include("secrets.h")
#include "secrets.h"
#else
#define WIFI_SSID "your-wifi-name"
#define WIFI_PASSWORD "your-wifi-password"
#define SERVER_URL "http://192.168.1.10:8000/api/readings"
#define API_KEY ""
#endif

const int PH_PIN = 34;         // ADC1, works while Wi-Fi is on
const int TURBIDITY_PIN = 35;  // ADC1
const int ONE_WIRE_PIN = 4;    // DS18B20 data, 4.7k pull-up to 3.3V

const float DIVIDER = 1.5;       // 10k/20k divider: sensor volts = pin volts * 1.5
const float PH7_VOLTS = 2.50;    // calibrate with pH 7 buffer
const float PH4_VOLTS = 3.03;    // calibrate with pH 4 buffer
const unsigned long PERIOD_MS = 10000;

OneWire oneWire(ONE_WIRE_PIN);
DallasTemperature thermometer(&oneWire);

// Average many samples to reduce ADC noise. Returns volts at the sensor output.
float readVolts(int pin) {
  uint32_t total = 0;
  for (int i = 0; i < 30; i++) {
    total += analogReadMilliVolts(pin);
    delay(10);
  }
  return total / 30 / 1000.0 * DIVIDER;
}

float voltsToPh(float volts) {
  float perPh = (PH4_VOLTS - PH7_VOLTS) / 3.0;
  return constrain(7.0 - (volts - PH7_VOLTS) / perPh, 0.0, 14.0);
}

// Curve published for the DFRobot SEN0189 turbidity sensor (2.5V to 4.2V).
float voltsToNtu(float volts) {
  if (volts < 2.5) return 3000.0;
  float ntu = -1120.4 * volts * volts + 5742.3 * volts - 4352.9;
  return constrain(ntu, 0.0, 3000.0);
}

void connectWifi() {
  if (WiFi.status() == WL_CONNECTED) return;
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  for (int i = 0; i < 20 && WiFi.status() != WL_CONNECTED; i++) delay(500);
}

void sendReading(float ph, float ntu, float celsius) {
  char body[160];
  snprintf(body, sizeof(body),
           "{\"device_id\":\"esp32-lakeside\",\"ph\":%.2f,\"turbidity\":%.1f,\"temperature\":%.1f}",
           ph, ntu, celsius);
  HTTPClient http;
  http.begin(SERVER_URL);
  http.addHeader("Content-Type", "application/json");
  if (strlen(API_KEY) > 0) http.addHeader("X-API-Key", API_KEY);
  int status = http.POST(body);
  Serial.printf("%s -> HTTP %d\n", body, status);
  http.end();
}

void setup() {
  Serial.begin(115200);
  thermometer.begin();
  WiFi.mode(WIFI_STA);
}

void loop() {
  thermometer.requestTemperatures();
  float celsius = thermometer.getTempCByIndex(0);
  if (celsius == DEVICE_DISCONNECTED_C) {
    Serial.println("Temperature sensor not found; reading skipped.");
  } else {
    float ph = voltsToPh(readVolts(PH_PIN));
    float ntu = voltsToNtu(readVolts(TURBIDITY_PIN));
    connectWifi();
    if (WiFi.status() == WL_CONNECTED) sendReading(ph, ntu, celsius);
    else Serial.println("No Wi-Fi; reading not sent.");
  }
  delay(PERIOD_MS);
}
