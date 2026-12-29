# Changelog

<!--next-version-placeholder-->
## unreleased

- raise `ServerError` with a readable message when count endpoints fail

## v0.4.1 (2026-12-25)

- compabitiliby with newer `aiohttp` versions

## v0.4.0 (2026-12-24)

- enable python 3.15, remove 3.10 support after end-of-life
- safe mode for `craft` utility
- support for `category_encoders` package
- maintenance fixes

## v0.3.1 (2026-05-26)

- add README badges and pypi classifiers in `pyproject.toml`
- maintenance fixes

## v0.3.0 (2026-05-07)

- updated backend URLs to `aiodp.eu` endpoints
- AI model construction feature, indexing into Python AI libraries

## v0.2.5 (2025-11-06)
- Temporarily removed client-side checks on `update` calls since they weren't comprehensive enough and in some cases prohibited users from doing legitimate update requests.

## v0.2.4 (2025-11-05)
- All web requests will now be made with a preconfigured timeout of 10 seconds. This can also be set using `request_timeout` in the configuration.

## v0.2.3 (2025-10-03)
 - The `get_asset_from_platform` function now also raises a `KeyError` when the requested asset cannot be found.

## v0.2.2 (2025-09-23)
 - Added `aiod.bookmarks` module
 - Added `aiod.get` function for fetching any asset type
 - Added a way to authenticate using a `client_secret`
 - Make Python 3.10 compatible by removing the use of `tomllib`

## v0.2.1 (2025-09-16)

- `create_token(write_to_file=True)` now works even if the parent directories don't exist
- Add a `replace` function for all asset types which completely replaces the asset

## v0.2.0 (2025-09-15)

- Added [authentication](api/authentication.md) to allow authenticated requests.
- Default to version 2 of the REST API.
- Added new methods for uploading, updating, and deleting assets.
- Added new methods obtaining information on taxonomies.
- Updated the documentation significantly.


## v0.1.0 (2023-12-06)

- First release of `aiondemand`!
