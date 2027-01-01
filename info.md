# weenect

[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![hacs_badge](https://img.shields.io/badge/HACS-Default-orange.svg?style=for-the-badge)](https://github.com/custom-components/hacs)
[![License][license-shield]](LICENSE.md)

![Project Maintenance][maintenance-shield]
[![BuyMeCoffee][buymecoffeebadge]][buymecoffee]

[![Community Forum][forum-shield]][forum]

_Homeassistant Custom Component for [https://my.weenect.com/](https://my.weenect.com/)._

**This component will set up the following platforms.**

Platform | Description
-- | --
`binary_sensor` | Adds sensors to show the connection status of your trackers.
`button` | Start or stop Super Live, ring, vibrate, blink the light or request a location update on supported trackers.
`device_tracker` | Adds your trackers as device_trackers so they appear on the map.
`sensor` | Shows battery, last communication, last update rate, SMS and call usage when reported.

Use the Weenect app to change tracking mode. The Update Rate selector is unavailable and `weenect.set_update_interval` returns an error. The last reported interval is read-only. Subscription dates, GSM strength in dB and other values missing from V5 show as unknown.

![example][exampleimg]
![configuration][configurationimg]

## Services

### weenect.activate_super_live

Activate the super live mode.

### weenect.refresh_location

Request a location update.

### weenect.ring

Let the tracker ring.

### weenect.vibrate

Let the tracker vibrate.

<a href="https://www.buymeacoffee.com/eifinger" target="_blank"><img src="https://www.buymeacoffee.com/assets/img/custom_images/black_img.png" alt="Buy Me A Coffee" style="height: auto !important;width: auto !important;" ></a><br>

[buymecoffee]: https://www.buymeacoffee.com/eifinger
[buymecoffeebadge]: https://img.shields.io/badge/buy%20me%20a%20coffee-donate-yellow.svg?style=for-the-badge
[commits-shield]: https://img.shields.io/github/commit-activity/y/eifinger/hass-weenect?style=for-the-badge
[commits]: https://github.com/eifinger/hass-weenect/commits/main
[exampleimg]: https://github.com/eifinger/hass-weenect/blob/main/example.png?raw=true
[configurationimg]: https://github.com/eifinger/hass-weenect/blob/main/configuration.png?raw=true
[forum-shield]: https://img.shields.io/badge/community-forum-brightgreen.svg?style=for-the-badge
[forum]: https://community.home-assistant.io/t/custom-integration-weenect/300996
[license-shield]: https://img.shields.io/github/license/eifinger/hass-weenect.svg?style=for-the-badge
[maintenance-shield]: https://img.shields.io/badge/maintainer-Kevin%20Stillhammer%20%40eifinger-blue.svg?style=for-the-badge
[releases-shield]: https://img.shields.io/github/release/eifinger/hass-weenect.svg?style=for-the-badge
[releases]: https://github.com/eifinger/hass-weenect/releases
