# Home Assistant to Philips RFX9600

[![Available in Marketplace](https://img.shields.io/badge/Marketplace-Available-41BDF5)](#installation-with-marketplace)
[![maintained](https://img.shields.io/maintenance/yes/2026.svg)](#)
[![maintainer](https://img.shields.io/badge/maintainer-%20%40petes--UK-blue.svg)](#)
[![version](https://img.shields.io/github/v/release/peteS-UK/rfx9600)](#)


This custom component implements a device with 4 relay switches and 4 read-only power-sense binary sensors for Home Assistant. 

The integration is a Local Polling integration but polling is only every 240 seconds for the relays states, since the device state being changed frequently outside of Home Assistant seems unlikely.  The power sense inputs are polled every 60 seconds by default, and this may be set during installation or later through the options.

## Installation with Marketplace

The [Marketplace](https://www.home-assistant.io/integrations/marketplace/) is built into **Home Assistant 2026.11 and later**; no separate store installation is needed.

1. As an administrator, open **Settings → Marketplace** and accept its first-use notice if prompted.
2. Search for **Philips RFX9600** and open its page.
3. Choose **Install**, review the version, then confirm **Install**. Account setup opens when installation finishes; continue with [Configuration](#configuration). A fresh installation does not need a restart.

Existing HACS installations migrate automatically when you upgrade Home Assistant to 2026.11. Your installed integration and updates carry over; you do not need to reinstall it.

## Installation with HACS

For older versions of Home Assistant, you can install via Home Assistant Community Store - aka [HACS](https://hacs.xyz/).  Search for **Philips RFX9600** and install the integration.

## Manual Installation
If you want to download the integration manually, create a new folder called rfx9600 under your custom_components folder in your config folder.  If the custom_components folder doesn't exist, create it first.  Once created, download the files and folders from the [github repo](https://github.com/peteS-UK/rfx9600/tree/main/custom_components/rfx9600) into this new rfx9600 folder.

Once downloaded either via HACS or manually, restart your Home Assistant server.

Configuration is done through the Home Assistant UI.  Once you're installed the integration, go into your Integrations (under Settings, Devices & Services), select Add Integration, and choose the Philips RFX9600 integration, or click the shortcut button below (requires My Homeassistant configured).

[![Add Integration to your Home Assistant
instance.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=rfx9600)

## Configuration

You can select the IP address and name of the RFX.  You can also optionally name the relays and power sense inputs, or leave them as their default values.

## RS232 service

The integration now exposes an action/service `rfx9600.send_rs232` to send serial commands over the RFX9600.

Service data:

- `port` (required): RS232 port number (`1`-`4`)
- `command` (required): ASCII command string to send
- `baud_rate` (required): one of `2400`, `4800`, `9600`, `14400`, `19200`, `28800`, `31250`, `38400`, `57600`, `115200`
- `stop_bits` (required): `1`, `1.5`, or `2`
- `parity` (required): `none`, `even`, `odd`, `mark`, or `space`
- `data_bits` (required): `5`, `6`, `7`, or `8`
- `duration_ms` (optional, default `500`)
- `repeat_count` (optional, default `1`)

Example:

```yaml
action: rfx9600.send_rs232
data:
  port: 1
  command: "PWR ON\r"
  baud_rate: 9600
  stop_bits: 1
  parity: none
  data_bits: 8
```
