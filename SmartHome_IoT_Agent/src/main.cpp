#include <Arduino.h>
#include <WiFi.h>
#include "config.h" // configuration file for Wi-Fi and server settings
#include <ArduinoJson.h>
#include <HTTPClient.h>   
#include <WiFiType.h>
#include "nvs_flash.h"



//Definire pini 
const int PIN_LDR = 34; //Citire analogica (Lumina)
const int PIN_NTC = 35; //Citire Analogica (Temperatura)
const int PIN_PIR = 23; //Citire digitala (Miscare)
const int PIN_SUNET = 22; //Citire digitala (Sunet)


void connectToWiFi() {
  Serial.print("Initializare Wi-Fi pentru: ");
  Serial.println(WIFI_SSID);

  // Mici pauze pentru a lasa tensiunea pe bara de 3.3V sa se stabilizeze
  WiFi.persistent(false);
  WiFi.disconnect(true, true);
  delay(500);

  WiFi.mode(WIFI_STA);
  delay(200);

  // Reducem puterea antenei la 11dBm ca sa nu traga un varf masiv de curent
  WiFi.setTxPower(WIFI_POWER_11dBm);
  delay(100);

  Serial.println("Pornire apel WiFi.begin()...");
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 25) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\n✅ Wi-Fi Conectat!");
    //Serial.print("Adresă IP ESP32  ");
    
  } else {
    Serial.println("");
    Serial.printf("❌ Conectare eșuată! Cod status Wi-Fi: %d\n", WiFi.status());
  }
}





float temp(float x);
int lightLevel(float x);
//int myFunction(int, int);

void setup() {
  // put your setup code here, to run once:
  //int result = myFunction(2, 3);
  Serial.begin(115200);
  delay(1000);
  Serial.println("---Sistem IOT Pornit. Se initialiozeaza senzorii---");

  // // 2. FORȚĂM ȘTERGEREA ȘI REINITIALIZAREA MEMORIEI RADIO NVS
  // nvs_flash_erase();
  // nvs_flash_init();
  // delay(500);

//configurare pini
  //pinMode(PIN_LDR, INPUT);
  //pinMode(PIN_NTC, INPUT);
  pinMode(PIN_PIR, INPUT);
  pinMode(PIN_SUNET, INPUT);

  connectToWiFi();

}

void sendDataToServer(const String& jsonData) {
  if(WiFi.status() == WL_CONNECTED) {
    // Implementation for sending data to server
  HTTPClient http;
  http.begin(SERVER_URL); // Specify the server URL
    http.addHeader("Content-Type", "application/json"); // Specify content-type header

    int httpResponseCode = http.POST(jsonData); // Send the request

    if (httpResponseCode > 0) {
Serial.printf(" Response HTTP: %d\n", httpResponseCode);
    } else {
      Serial.printf("❌ Eroare la trimitere POST: %s\n", http.errorToString(httpResponseCode).c_str());
    }

    http.end(); // Închidem conexiunea
  } else {
    Serial.println("⚠️ Wi-Fi deconectat. Încercare de reconectare...");
    connectToWiFi();
  }
}



void loop() {
  // put your main code here, to run repeatedly:
  //Citire Senzori Analogici (0-4095)
  int ldrValue = analogRead(PIN_LDR);
  int ntcValue = analogRead(PIN_NTC);
  //Citire Senzori Digitali
  bool motion = (digitalRead(PIN_PIR) == HIGH);
  bool sound = (digitalRead(PIN_SUNET) == LOW)  ;

  // Conversii in valori sugestive
  float temperaturaCelsius = temp(ntcValue);
  int percentLight = lightLevel(ldrValue);
  Serial.printf("🔍 RAW Analog Read Pin 34: %d\n", analogRead(PIN_LDR));

   // Json document creation
   JsonDocument doc;
   doc["Temperature"] = temperaturaCelsius;
   doc["LightLevel"] = percentLight;
   doc["Motion"] = motion;
   doc["Sound"] = sound;

   // serialize the JSON document to a string
   String jsonOutput;
   serializeJson(doc, jsonOutput);

   // print the JSON output to the serial monitor for debugging
  Serial.print("Pachet JSON generat: ");
  Serial.println(jsonOutput);

  // sending the JSON data to the server
  sendDataToServer(jsonOutput);

  // Așteptăm 3 secunde între citiri
  delay(3000);





}

// // put function definitions here:
float temp(float x) {
  //Constante pentru calculul temperaturii
  const float BETA = 3950.0;       
  const float R0 = 10000.0;        
  const float T0_K = 298.15;     
  const float Rref = 10000.0;      
  const float ALARM_TEMP_LIMIT = 10.0; 
  const float TEMP_OFFSET = 0.0; 
  volatile float currentTempCelsius = 0.0; 

    float Vout = x / 4095.0;
    if(Vout >= 1.0) Vout = 0.999;
    if(Vout <= 0.0) Vout = 0.001;
    if(Vout >= 1.0) Vout = 0.99;
    if(Vout <= 0.0) Vout = 0.01;

    float Rntc = Rref *  (1.0 - Vout)/Vout;
    float tempK = 1.0 / ( (1.0/BETA) * log(Rntc/R0) + (1.0/T0_K) );
    float celsius = tempK - 273.15 + TEMP_OFFSET; 
    

  
  return celsius;
}
int lightLevel(float x) {
int procent = map(x, 0, 4095, 0, 100);
  
  // Ne asiguram ca valoarea ramane strict intre 0 si 100
  if(procent > 100) procent = 100;
  if(procent < 0) procent = 0;
  
  return procent;
}