// Arduino Uno, 10-bit ADC. CSV: sequence,millis,A0,A1,A2,A3
const uint8_t pins[] = {A0, A1, A2, A3};
const uint32_t intervalMs = 100;
uint32_t previous = 0;
uint32_t sequence = 0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  const uint32_t now = millis();
  const uint32_t slots = (now - previous) / intervalMs;
  if (!slots) return;
  previous += slots * intervalMs;
  sequence += slots - 1; // expose missed slots rather than burst sampling
  uint16_t adc[4];
  for (uint8_t i = 0; i < 4; ++i) adc[i] = analogRead(pins[i]);
  Serial.print(sequence++);
  Serial.print(',');
  Serial.print(now);
  for (uint8_t i = 0; i < 4; ++i) {
    Serial.print(',');
    Serial.print(adc[i]);
  }
  Serial.println();
}
