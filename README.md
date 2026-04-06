# RK-002 MIDI Mapper

## Project Goal
I recently acquired a very nice piece of kit, the TC Electronics G System. It can act as a MIDI controller, but its implementation is quite limited. It is limited to one MIDI channel, and can only send one Program Change message when the patch is loaded. It can also send a CC toggle message on that same channel. That did not work with my setup where I wanted to changes the presets on multiple devices independently on multiple different midi channels. 

To make the G System act as a more complete MIDI controller, in line with what products from Morningstar can do, the main strategy is to use MIDI mapping.Tthe G System sends a message (PC in this case), we intercept that and resend multiple more PC messages on the appropriate channels.

You can do this in software, but I really wanted the setup to be independent of a laptop. There where a number of possible MIDI mapping solutions, but some where very expensive (Morningstar, MC6 or higher) or could not send multiple messages in reply to one message (CME midi mapping devices). 

My solution was to write my own mapper that runs on a [Retrokits RK-002](https://retrokits.com/shop/rk002/) smart MIDI cable, an Arduino-programmable inline MIDI cable. The logic runs on the cable itself, making it a standalone hardware solution compatible with any MIDI devices. 

This repository allows you to quickly create the Arduino C++ code that can run on the RK-002. 

**Acknowledgements** I am a data scientist in my day job, but you might be surprised that I am quite skeptical towards the claims of big American tech firms when it comes to what AI can and cannot do. But Claude Code has been instrumental in quickly getting this tool together. It did require me working closely with the agent to get the most out of it. But the sketch generation script was vibe coded, and I checked its quality by running the appropriate tests. 

---

## Mapping Format

Mappings are defined in plain-text `.map` files. Each line describes one rule:

```
PC(0,5) -> PC(1,0), PC(2,3)
CC(0,7,64) -> CC(1,7,64), CC(2,11,100)
Note(0,60,100) -> Note(1,64,80)
```

For a more elaborate example see [`my_tc_gsystem_setup/my_mapping_setup.map`](my_tc_gsystem_setup/my_mapping_setup.map). 

### Message types

| Type | Arguments |
|------|-----------|
| `PC` | `(channel, program)` |
| `CC` | `(channel, cc_number, value)` |
| `Note` | `(channel, note, velocity)` |

All numbers are 0-based, matching the RK-002's native addressing (channels 0–15, programs 0–127, etc.).

### Wildcards

Use `*` where you want to match or mirror a value:

- **Input side:** `*` matches all values — e.g. `PC(0,*)` matches any program on channel 0
- **Output side:** `*` mirrors the incoming value — e.g. `PC(1,*)` sends whatever program was received

```
# Forward all PC messages from channel 0 to channels 1 and 2
PC(0,*) -> PC(1,*), PC(2,*)

# Map CC 7 on channel 0, mirror value to channel 1, fix value on channel 2
CC(0,7,*) -> CC(1,7,*), CC(2,7,64)
```

`channel` is mandatory and cannot be `*`.

Lines starting with `#` are comments. Blank lines are ignored.

---

## Generating a Sketch

Once you have a `.map` file, run the generator to produce an Arduino sketch:

```bash
python generate_sketch.py my_mapping.map output.ino
```

Upload `output.ino` to the RK-002 using the Arduino IDE with the [Retrokits board package](https://retrokits.com/rk002-duy/) installed.
