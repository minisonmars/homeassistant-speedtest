# Speedtest NG for Home Assistant

[![Open your Home Assistant instance and open this repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=minisonmars&repository=homeassistant-speedtest&category=integration)

A custom integration that runs Speedtest.net tests using
[`speedtest-ng`](https://github.com/marcomsousa/speedtest-ng) in place of the
archived `speedtest-cli` used by the core `speedtestdotnet` integration.

It is a port of the core integration, so it behaves the same way, with these differences:

- **Own domain (`speedtest_ng`)**: runs alongside the core integration with separate entities.
- **Manual only**: no automatic polling and no test at startup. Trigger a test with
  `homeassistant.update_entity` on any of the sensors.
- **Jitter** is exposed as an attribute on the ping sensor.
- A **Server** sensor shows where the test ran (e.g. `Watford, United Kingdom`), with sponsor, distance (km) and coordinates as attributes.
- Missing values in a result keep the previous state instead of raising an error.

Entities (device "SpeedTest NG"): `sensor.speedtest_ng_download`, `_upload`, `_ping`, `_server`
(entity IDs follow your HA naming, so check Settings > Entities).

## Icon

Brand images live in `custom_components/speedtest_ng/brand/` (shown by HA 2026.3 and later); editable sources are in `assets/`. The artwork is original and not affiliated with Ookla or Speedtest.net.

## Install with HACS

1. Click the button above (or HACS > three dots > Custom repositories > add this repo URL, category **Integration**).
2. Download **Speedtest NG**, then restart Home Assistant.
3. Settings > Devices & services > Add integration > **Speedtest NG**.
4. Optional: Configure > pick a server instead of Auto Detect.

## Run a test

```yaml
action: homeassistant.update_entity
data:
  entity_id:
    - sensor.speedtest_ng_download
    - sensor.speedtest_ng_upload
    - sensor.speedtest_ng_ping
```

## Notes

- Requires Home Assistant 2026.12.0 or later (uses `probatio` and `OptionsFlowWithReload` as in core at that version).
- `speedtest-ng` is pinned to 3.1.0. It is a young single-maintainer fork (Apache-2.0); review before bumping.
- Based on Home Assistant Core's `speedtestdotnet` integration (Apache-2.0).
