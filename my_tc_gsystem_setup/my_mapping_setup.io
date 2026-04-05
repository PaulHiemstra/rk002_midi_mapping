#include <RK002.h>

bool RK002_onProgramChange(byte channel, byte nr) {
  if (channel == 0 && nr == 0) {
    RK002_sendProgramChange(1, 0);
    RK002_sendProgramChange(2, 1);
    return false;
  }
  if (channel == 0 && nr == 1) {
    RK002_sendProgramChange(1, 0);
    RK002_sendProgramChange(2, 1);
    return false;
  }
  if (channel == 0 && nr == 2) {
    RK002_sendProgramChange(1, 0);
    RK002_sendProgramChange(2, 1);
    return false;
  }
  if (channel == 0 && nr == 5) {
    RK002_sendProgramChange(1, 1);
    RK002_sendProgramChange(2, 2);
    return false;
  }
  if (channel == 0 && nr == 6) {
    RK002_sendProgramChange(1, 1);
    RK002_sendProgramChange(2, 3);
    return false;
  }
  if (channel == 0 && nr == 7) {
    RK002_sendProgramChange(1, 1);
    RK002_sendProgramChange(2, 2);
    return false;
  }
  if (channel == 0 && nr == 8) {
    RK002_sendProgramChange(1, 1);
    RK002_sendProgramChange(2, 2);
    return false;
  }
  if (channel == 0 && nr == 10) {
    RK002_sendProgramChange(1, 2);
    RK002_sendProgramChange(2, 4);
    return false;
  }
  if (channel == 0 && nr == 11) {
    RK002_sendProgramChange(1, 3);
    RK002_sendProgramChange(2, 6);
    return false;
  }
  if (channel == 0 && nr == 12) {
    RK002_sendProgramChange(1, 3);
    RK002_sendProgramChange(2, 6);
    return false;
  }
  if (channel == 0 && nr == 13) {
    RK002_sendProgramChange(1, 4);
    RK002_sendProgramChange(2, 5);
    return false;
  }
  return true;
}

void setup() {}
void loop() {}
