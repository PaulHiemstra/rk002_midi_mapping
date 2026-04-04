# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Goal

A MIDI mapper that translates incoming MIDI messages into one or more outgoing MIDI messages. Key use case: a single Program Change (PC) message triggers multiple PC messages on different channels, enabling preset changes across multiple devices simultaneously.

The mapper runs on a Retrokits RK-002 smart MIDI cable — an Arduino-programmable inline MIDI cable. Logic executes on the cable itself, making it a standalone hardware solution compatible with any MIDI devices.

## Development Environment

- Language: C++ (Arduino)
- IDE: Arduino IDE with the Retrokits board package
- Board manager URL: `https://retrokits.com/rk002/arduino/package_retrokits_index.json`
- Board selection: "Retrokits RK002"
- Upload: via Arduino IDE, which launches the RK-002 loader (black connector → MIDI-out, orange → MIDI-in)

## RK002 Arduino API

Every sketch must include:
```cpp
#include <RK002.h>
```

`RK002_DECLARE_INFO("name", "author@email.com", "1.0", "uuid")` is optional — it is only needed when uploading via the Arduino IDE. The web-based DUY editor does not require it.

### MIDI Callbacks (return `false` to suppress passthrough, `true` to pass through)

```cpp
bool RK002_onNoteOn(byte channel, byte key, byte velocity)
bool RK002_onNoteOff(byte channel, byte key, byte velocity)
bool RK002_onPolyPressure(byte channel, byte key, byte value)
bool RK002_onControlChange(byte channel, byte nr, byte value)
bool RK002_onProgramChange(byte channel, byte nr)
bool RK002_onChannelPressure(byte channel, byte val)
bool RK002_onPitchBend(byte channel, int val)
bool RK002_onChannelMessage(byte sts, byte d1, byte d2)  // generic, all channel traffic
bool RK002_onSystemExclusive(unsigned n, const byte *data)
bool RK002_onClock()
bool RK002_onStart(), RK002_onContinue(), RK002_onStop()
bool RK002_onSongSelect(byte songsel)
bool RK002_onSongPosition(unsigned pos)
bool RK002_onActiveSensing(), RK002_onReset(), RK002_onTuneRequest()
void RK002_onHeartBeat()                        // called at 100Hz (every 10ms)
void RK002_onParamChange(unsigned param_nr, int val)  // only fires when value changes
void RK002_onParamSet(unsigned param_nr, int val)     // fires on every set
```

### MIDI Send Functions

```cpp
RK002_sendNoteOn(byte channel, byte key, byte velocity)
RK002_sendNoteOff(byte channel, byte key, byte velocity)
RK002_sendPolyPressure(byte channel, byte key, byte val)
RK002_sendControlChange(byte channel, byte nr, byte val)
RK002_sendProgramChange(byte channel, byte nr)
RK002_sendChannelPressure(byte channel, byte val)
RK002_sendPitchBend(byte channel, int position)  // -8192 to 8191
RK002_sendSystemExclusive(unsigned n, const byte *data)
RK002_sendClock()
RK002_sendStart(), RK002_sendContinue(), RK002_sendStop()
RK002_sendSongSelect(byte songsel)
RK002_sendSongPosition(unsigned songpos)
RK002_sendActiveSensing(), RK002_sendReset(), RK002_sendTuneRequest()
RK002_sendChannelMessage(byte sts, byte d1, byte d2)  // raw channel message
RK002_sendBytes(unsigned n, const byte *dat)          // raw MIDI bytes
```

### Clock

```cpp
RK002_clockSetTempo(unsigned int bpm_x10)  // BPM × 10 (e.g. 1200 = 120.0 BPM)
RK002_clockGetTempo()
RK002_clockSetMode(unsigned int mode)      // 0=auto, 1=internal, 2=external
RK002_clockIsExtern()
RK002_clockTap()
```

### User Parameters (configurable via SysEx/DUY portal)

```cpp
RK002_DECLARE_PARAM(NAME, size, min, max, default)
RK002_paramGet(unsigned param_nr)
RK002_paramSet(unsigned param_nr, int val)
```

### Utilities

```cpp
RK002_printf(const char *fmt, ...)  // debug output via SysEx
```
