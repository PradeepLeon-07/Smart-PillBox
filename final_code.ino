
#include <Wire.h>
#include <RTClib.h>

RTC_DS3231 rtc;

const int targetHour = 22;
const int targetMinute = 56;

const int reedPin = 2;
const int buzzerPin = 8;
const int ledPin = 13;

bool alarmActive = false;
bool doseTakenToday = false;
unsigned long lastUpdate = 0;
unsigned long pulseTimer = 0;

void setup() {
  Serial.begin(9600);
  delay(1000); 
  Serial.println("1. Power On: Serial is working.");

  Wire.begin(); 
  Serial.println("2. I2C Bus initialized.");

  if (!rtc.begin()) {
    Serial.println("3. ERROR: RTC NOT FOUND. CHECK WIRING.");
  } else {
    Serial.println("3. SUCCESS: RTC FOUND.");
  }
}

void loop() {
  DateTime now = rtc.now(); 

  int sensor = digitalRead(reedPin); 

  int currentMinutes = (now.hour() * 60) + now.minute();
  int alarmMinutes = (targetHour * 60) + targetMinute;

  if (currentMinutes >= alarmMinutes && !doseTakenToday) {
    alarmActive = true;
  }
  if (alarmActive) {
    if (sensor == LOW) { 
      if (millis() - pulseTimer > 500) {
        bool state = !digitalRead(ledPin);
        digitalWrite(ledPin, state);
        if (state) tone(buzzerPin, 1000);
        else noTone(buzzerPin);
        pulseTimer = millis();
      }
    } 
    else { 
      alarmActive = false;
      doseTakenToday = true;
      digitalWrite(ledPin, LOW);
      noTone(buzzerPin);
      Serial.println("\n>>> EVENT: DOSE TAKEN SUCCESSFULLY <<<");
    }
  }

  
  if (now.hour() == 3 && now.minute() == 0) {
    doseTakenToday = false;
  }

  if (millis() - lastUpdate > 1000) {
    printStatus(now, sensor);
    lastUpdate = millis();
  }
}

void printStatus(DateTime now, int sensor) {
  Serial.print("TIME: ");
  if (now.hour() < 10) Serial.print('0');
  Serial.print(now.hour());
  Serial.print(":");
  if (now.minute() < 10) Serial.print('0');
  Serial.print(now.minute());
  Serial.print(":");
  if (now.second() < 10) Serial.print('0');
  Serial.print(now.second());

  Serial.print(" | LID: ");
  Serial.print(sensor == LOW ? "CLOSED" : "OPEN");

  Serial.print(" | DOSE: ");
  Serial.print(doseTakenToday ? "DONE" : "PENDING");

  Serial.print(" | ALARM: ");
  Serial.print(alarmActive ? "ACTIVE" : "OFF");

  Serial.print(" | NEXT: ");
  if (targetHour < 10) Serial.print('0');
  Serial.print(targetHour);
  Serial.print(":");
  if (targetMinute < 10) Serial.print('0');
  Serial.print(targetMinute);

  Serial.println();
}