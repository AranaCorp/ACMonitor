/*----------------------------------------------------------------------
  Project : Test
  Author : AranaCorp
  Version : V01
  Date : 7/4/2020

  Summary :
  Hardware :
     - Arduino UNO x1
    - usbserial x1
    - usbserialIn x1        https://www.aranacorp.com/fr/communiquez-avec-votre-arduino/

  www.aranacorp.com
  ----------------------------------------------------------------------*/
//Variables
String msg ;
long counter;

void setup() {
  //Init Serial USB
  Serial.begin(115200);
  delay(500);
  Serial.println(F(">> Initialize System"));
}
void loop() {
  readSerialPort();
  counter++;
  Serial.println(counter);
  delay(10);
}
void readSerialPort() { /* function readSerialPort */
  ////Write something into the serial monitor to test serial communication
  while (Serial.available()) {
    delay(10);
    if (Serial.available() > 0) {
      char c = Serial.read();   //gets one byte from serial buffer
      msg += c; //makes the string readString
    }
  }
  if (msg.length() > 0) {
    Serial.println(">> " + msg);
    msg = "";
  }
}
