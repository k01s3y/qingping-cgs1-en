# Yandex Weather on the CGS1

In the Windows installer, enter your [Yandex Weather API key for Smart Home](https://yandex.ru/pogoda/b2b/console/smarthome), city name, latitude, longitude and UTC offset. You can skip the key when you first install the app. The weather page will show setup instructions and the service will make no requests to Yandex.

The city name is a display label. The coordinates determine the forecast. The clock and update schedule use a fixed UTC offset. For example, UTC+05:30 is 330 minutes ahead of UTC. If your region observes daylight saving time, update the offset manually when the clocks change.

The page shows current conditions, actual and feels-like temperatures in °C, and wind speed in m/s. The service requests a 48-hour forecast. Use **Today** and **Tomorrow** to browse the hours that fall on those two local dates. If hourly icons fail to load, the page displays short text labels for recognized weather conditions.

## Update schedule

The service schedules requests in the city's local time.

| Local time | Requests | Interval |
| --- | ---: | ---: |
| 00:00–06:00 | 5 | 72 minutes |
| 06:00–00:00 | 25 | 43 minutes 12 seconds |

While visible, the page checks the device's local cache once a minute. Swiping between pages does not use any of your Yandex quota. The service skips missed updates and limits attempts to 30 in any 24 hours and 1,000 in any 31 days. Failed network requests and rejected keys count toward these limits. Other apps using the same key can exhaust the shared quota sooner.

The request history survives changes to the key or city. When the coordinates stay the same, the most recent forecast can appear immediately. If the coordinates change, the service waits for the next available request. If an update fails, the page keeps the last forecast and marks it as outdated.

## Files and privacy

The service reads its settings from `/data/custom/cgs1-weather/` on startup. The installer sends the settings separately from the program. Keep the contents of this folder private.

| File | Purpose |
| --- | --- |
| `key` | Personal API key on a single line, with file permissions `0600`. |
| `location.json` | City name, coordinates and UTC offset, with file permissions `0600`. |
| `cacert.pem` | Trusted certificates for HTTPS. |
| `quota.json` | Request timestamps preserved across restarts. |
| `last-weather.json` | Last successful forecast response and a location identifier. |

A sample `location.json` with a fictional city and test coordinates looks like this.

```json
{"city":"Demo","lat":-12.25,"lon":45.75,"utcOffsetMinutes":330}
```

Save the file as UTF-8. Use a city name of 1–64 characters without control characters or angle brackets. Latitude ranges from −90 to 90 and longitude from −180 to 180. The UTC offset must be a whole number of minutes from −720 to 840.

The device sends the coordinates to `api.weather.yandex.ru` in a GraphQL query and includes the API key only in the request header. It downloads icons separately from `yastatic.net/weather/` without the key and caches them in memory. Both connections verify the HTTPS certificate. The interface gets forecasts and icons from the local service.

## Troubleshooting

On the CGS1 itself, `http://127.0.0.1:8766/weather` returns JSON even without a key. The value `ok: false` means that no forecast is available yet. Check `error_code` for details.

| Code | What to check |
| --- | --- |
| `setup_key` | Enter a valid key in the installer. |
| `setup_location` | Check the coordinates, city name and UTC offset. |
| `setup_ca` | Run the installer again to restore the HTTPS certificates. |
| `warming_up`, `waiting_slot` | The service is fetching the forecast or waiting for the next scheduled request. |
| `auth` | Yandex rejected the key. Check your key and API access. |
| `network`, `schema` | Check the internet connection and device time. The API response format may also have changed. |
| `budget` | The service could not read or save its request history. Check free space and file permissions. |
| `rate_limit` | Yandex reported that the request limit was reached. |

## Offline tests

Run these commands from the `weather` directory. The final test requires Python 3 and Qt 5's `qmlscene` on Linux or WSL. All tests use synthetic data. They require no API key or device and send no requests to Yandex.

```sh
node test-weather-schedule.js
node test-weather-service.js
node test-weather-service-review.js
python3 test-weather-page.py
```
