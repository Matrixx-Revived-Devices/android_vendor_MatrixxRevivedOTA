# MatrixxRevived OTA

OTA update metadata for MatrixxRevived (Android 17, based on LineageOS 24.0).

## For maintainers
1. Build your device and run `vendor/matrixx/build/tools/createjson.sh <codename>`.
   It writes `vendor/MatrixxOTA/<codename>.json` (this repo).
2. Check the `download`, `maintainer` and `support_group` fields.
3. Add a changelog at `changelogs/<codename>.txt`.
4. Open a pull request to `lineage-24.0`.

See `device.json.example` for the format.
