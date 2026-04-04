#include <RK002.h>

bool RK002_onProgramChange(byte channel, byte nr) {
  if (channel == 0 && nr == 1) {
    RK002_sendProgramChange(1, 1);
    RK002_sendProgramChange(2, 2);
    return false;
  }
  return true;
}

void setup() {}
void loop() {}
