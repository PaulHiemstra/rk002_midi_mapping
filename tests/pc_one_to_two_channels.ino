#include <RK002.h>

RK002_DECLARE_INFO("PC Mapper", "you@email.com", "1.0", "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx")

#define IN_CHANNEL  0  // listen on MIDI ch 1 (0-based)
#define OUT_CHANNEL_A 1  // send to MIDI ch 2
#define OUT_CHANNEL_B 2  // send to MIDI ch 3

bool RK002_onProgramChange(byte channel, byte nr) {
  if (channel == IN_CHANNEL) {
    RK002_sendProgramChange(OUT_CHANNEL_A, nr);
    RK002_sendProgramChange(OUT_CHANNEL_B, nr);
    return false; // suppress the original message
  }
  return true;
}

void setup() {}
void loop() {}
