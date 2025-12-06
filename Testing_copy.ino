#include <Wire.h>
#include <Adafruit_INA219.h>
Adafruit_INA219 ina219;
int V_sensor = A3;
//int Temp_sensor = A0;
int C_sensor = A2;
int CFM_sensor = A1;
int Vib_sensor = A4;

float V_data, Temp_data, C_data, CFM_data, Vib_data;
float internalR = 212.0;
int frequency = 1000;

static const float tempF[] = {
   -40,  -20,    0,   20,   40,   60,   70,   80,   90,   100,  120,  140,  160,  180,  200,  220,  240
};

static const float resOhms[] = {
    613,  676,  744,  818,  895,  978, 1035, 1095, 1158, 1223, 1359, 1507, 1668, 1841, 2025, 2221, 2428
};



const int nPts = sizeof(tempF) / sizeof(tempF[0]);

const float Rfixed = 988.0;

float readTemp(int pin)
{
    // Read ADC
    int adc = analogRead(pin);
    float Vadc = adc * (5.0 / 1023.0);

    // Compute thermistor resistance (thermistor on top)
    float Rt = Rfixed * (Vadc / (5.0 - Vadc));

    // Find where Rt sits between table entries
    int i;
    for (i = 0; i < nPts - 1; i++) {
        if (Rt >= resOhms[i] && Rt <= resOhms[i + 1])
            break;
    }

    // If out of range, return nearest endpoint
    if (i == nPts - 1)
        return tempF[nPts - 1];
    if (Rt < resOhms[0])
        return tempF[0];

    // Linear interpolation:
    float R1 = resOhms[i];
    float R2 = resOhms[i + 1];
    float T1 = tempF[i];
    float T2 = tempF[i + 1];

    float fraction = (Rt - R1) / (R2 - R1);
    return T1 + fraction * (T2 - T1);
}

void setup() {
    // put your setup code here, to run once:
    Serial.begin(9600);
    pinMode(V_sensor, INPUT);
    //pinMode(Temp_sensor, INPUT);
    pinMode(C_sensor, INPUT);
    pinMode(CFM_sensor, INPUT);
    pinMode(Vib_sensor, INPUT);
    while (!Serial) {
        //will pause Zero, Leonardo, etc until serial console opens
        delay(1);
    }
        if (! ina219.begin()) {
        Serial.println("Failed to find INA219 chip");
        while (1) { delay(10); }
}
}


void loop() {
  
    V_data = analogRead(V_sensor);
    Temp_data = readTemp(A0);
    CFM_data = analogRead(CFM_sensor);
    Vib_data = analogRead(Vib_sensor);
    C_data = ina219.getCurrent_mA();


    Serial.print(V_data/42.1, 2);
    Serial.print(",");
    Serial.print(Temp_data);
    Serial.print(",");
    Serial.print(C_data, 2);
    Serial.print(",");
    Serial.println(CFM_data, 2);

    delay(frequency);
}
