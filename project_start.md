thoughts on how to start this project

#acceptance on of project finish

- a device/adapter with low latency, that can have any direct X controller conect to it (wire?/BT?) and then convert inputs to a NGC data signals to be sent to the gamecube.
- We want latency to be below 1 frame at least.  The lower the better of course

Hardware
- a raspberry pi can be used for prototyping but its certianly overkill.   an ESP32 with wireless abiliites would be more ideal
- a cut pinned ngc cable
- 

Datasheets needed
- NGC signal explanations (got it)
- Latancy projections

TESTING
- We should create an emulator that can recieve signals in place of an actual NGC and determin what the output is.  This is so we can test how it is expected to respond without hooking it up to an acutal ngc.  Also so we can test bitrate/timing

- the emulator sould have a pygame visuals and such, a logged feed back and what not.

- latenacy tests?

Languages

- Latency is an issue.  We can start by building a prototype in python but we will need a plan to convert to something faster at somepoint.

