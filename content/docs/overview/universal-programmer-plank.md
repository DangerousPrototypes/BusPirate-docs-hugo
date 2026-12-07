+++
weight = 20806
title = 'Universal Programmer Plank'
+++

The Universal Programmer (UP) plank is a 32-pin ZIF-socket adapter for reading, programming, identifying, and testing parallel memory, logic ICs, displays, 8-pin SPI devices, and 8-pin PIC devices with a Bus Pirate.

The plank is controlled by the Bus Pirate [Universal Programmer mode]({{< relref "/docs/command-reference/#universal-programmer-up" >}}). Firmware communicates with two MCP23S17 I/O expanders over SPI; the expanders drive and read the 32 ZIF socket pins. Additional signals sense and switch the chip Vcc and Vpp rails.

## Features

- 32-pin ZIF socket for supported memory, logic, display, and controller devices.
- Two 16-bit MCP23S17 SPI I/O expanders for `IO01`-`IO32`.
- Independently switched Vcc and Vpp rails.
- Vcc and Vpp voltage-sense inputs.
- Adapter hardware and voltage self-tests.
- 128 KB programmer buffer for file, EPROM, and verification workflows.
- Supports tested and experimental 27xx EPROM, 23xx mask-ROM, SRAM, DRAM, logic IC, display, SPI ROM, and PIC operations.

{{% alert context="warning" %}}
The Universal Programmer is experimental hardware and firmware. Confirm the device pinout and required Vcc/Vpp voltages before placing a device in the socket or powering it.
{{% /alert %}}

## Bus Pirate Connections

The Universal Programmer mode uses all eight Bus Pirate I/O connections:

| Bus Pirate pin | Label | Direction | Function |
|----------------|-------|-----------|----------|
| IO0 | `Vcc` | Input | Vcc rail voltage sense |
| IO1 | `Vpp` | Input | Vpp rail voltage sense |
| IO2 | `VccH` | Output | Select the high Vcc rail level |
| IO3 | `VppH` | Output | Select the high Vpp rail level |
| IO4 | `MISO` | Input | SPI data from the MCP23S17 expanders |
| IO5 | `CS` | Output | I/O expander chip select |
| IO6 | `CLK` | Output | SPI clock |
| IO7 | `MOSI` | Output | SPI data to the I/O expanders |

The Vcc and Vpp rails each have an off state, a normal Vcc state, and a high programming/identification state. The exact high voltages are adjusted on the adapter.

## ZIF Socket

The socket exposes `IO01`-`IO32`, which are controlled individually by the MCP23S17 expanders. UP commands print the required placement and power-pin mapping before applying power.

Devices with fewer than 32 pins are placed at the bottom of the socket, toward `IO16`/`IO17`, with pin 1 on the left. Pins shown as `[=]` are ordinary programmable I/O pins for that device.

{{% alert context="danger" %}}
Disconnect the target from the socket before running adapter hardware or voltage tests. Do not assume a printed placement diagram is a replacement for the device datasheet.
{{% /alert %}}

## Power and Programming Voltage

Provide a powered VOUT/Vref connection before entering or using UP mode. The current firmware checks for voltage but does not automatically enable the Bus Pirate power supply.

To provide a 5 volt VOUT from the Bus Pirate:

```text
W 5
```

Use the `test volts` command in UP mode to check the adapter's adjustable VccH and VppH outputs before programming. Do not select a high Vpp level until its required value has been confirmed for the exact target device.

## Typical Workflow

1. Disconnect all devices from the plank.
2. Run `m uniprog`.
3. Confirm VOUT is powered, then run `test hw` to verify the adapter.
4. Use `test volts` to check the programming voltage settings.
5. Place the target in the printed socket position.
6. Use the mode command appropriate for the target: `eprom`, `ram`, `logicic`, `display`, `spirom`, or `pic`.
7. Save useful buffer contents with `buffer write` before leaving UP mode.

{{% alert context="warning" %}}
Leaving UP mode frees its 128 KB buffer. Any unsaved data is lost, and the Bus Pirate disables VOUT during mode cleanup.
{{% /alert %}}

## Resources

- [Universal Programmer mode commands]({{< relref "/docs/command-reference/#universal-programmer-up" >}})
- Bus Pirate UP mode firmware: `src/mode/up.c`
- UP command implementations: `src/commands/up/`

## Get a Bus Pirate

{{% readfile "/_common/_footer/_footer-get.md" %}}

### Community

{{% readfile "/_common/_footer/_footer-community.md" %}}

### Documentation

{{% readfile "/_common/_footer/_footer-docs.md" %}}
