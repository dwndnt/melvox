# Changelog

All notable changes to MELVOX are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-28

### Added

- MELVOX premium dark-mode Streamlit interface.
- Full MELVOX logo, standalone mark, and favicon assets.
- Structured Streamlit workspace container.
- Apache-2.0 licensing information.
- Professional project documentation and deployment guidance.

### Changed

- Consolidated the application into a Streamlit-only implementation.
- Added explicit application version display.
- Updated README project and release status for the 1.1.0 release line.

### Known limitations

- YouTube retrieval depends on yt-dlp and source/network availability.
- FFmpeg must be installed in the runtime environment.
- Temporary server-side processing requires appropriate free-tier or
  production resource limits.
- Public deployments require abuse controls, authentication, quotas, and
  monitoring for production use.
