# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.2] 22-12-2026

### Added
- Shodanhunters source: hosts caught running AI/automated pentest tooling

### Removed

### Fixed
- Lists are no longer overwritten with an empty or collapsed list when sources fail:
  the update run now stops and keeps the previous lists

### Changed
- Shodanhunters feed is fetched with a dedicated bot user-agent (the host challenges browser agents)
- Update python image version to 3.15.3

## [1.2.1] 06-12-2026

### Added

### Removed

### Fixed

### Changed
- Update python version to 3.15.2

## [1.2] 06-11-2026

### Added

### Removed

### Fixed

### Changed
- Update python version to 3.14.10

## [1.1.9] 18-04-2026

### Added

### Removed
- ThreatFox feed was removed

### Fixed
- Removed unused html tag from code

### Changed
- List (table) with feeds updated

## [1.1.8] 11-04-2026

### Added
- Add new infrastructure to run Fortigate Honeypot

### Removed

### Fixed

### Changed
- Update python version to 3.14.3

## [1.1.7] 21-12-2025

### Added
- New document for integration with PfSense is created after original source was removed

### Removed
- Old PfSense instruction URL

### Fixed

### Changed

## [1.1.6] 21-12-2025

### Added

### Removed
- Python offical image was replaced with debian trixie to fix few security flows

### Fixed
- Job permission security (Github security alerts)

### Changed
- Update python version to 3.14.2 

## [1.1.5] 01-11-2025

### Added
 - OpenWRT instructions

### Removed

### Fixed
 - Hunters brain (RFC1918 reserved addresses)

### Changed
- Update python version to 3.14 

## [1.1.4] 07-07-2025

### Added
 - TreatFox source

### Removed
- Old list of IPEX DBL sources

### Fixed

### Changed
- Update python version to 3.13.3 
- Add tables for all IPEX DLB sources

## [1.1.3] 20-05-2025

### Added
 - Opensense Instructions

### Removed

### Fixed

### Changed

## [1.1.2] 20-05-2025

### Added

### Removed

### Fixed

### Changed
- Update python version to 3.13.3 

## [1.1.1] 04-03-2025

### Added
- Fortigate Instructions

### Removed
-  Wrong format code

### Fixed
- Home page URL redirection

### Changed
- Instruction URL's open in the new windows

## [1.1.0] 12-02-2025

### Added
- IPEX Hunters day one

### Removed
- Delete code from home page

### Fixed
- Last 3 changelog dates (older will be ignored)

### Changed
- Better "Features" list organization
- Update python version to 3.13.2

## [1.0.9] 03-02-2025

### Added

### Removed
- Expired URL

### Fixed 
  

### Changed
- Guide URL for Opensense

## [1.0.8] 03-02-2025

### Added


### Removed
- Removing SSLBL Botnet C2 IP Blacklist

### Fixed
#

### Changed

- Description

## [1.0.7] 11-09-2024

### Added

- Set update interval to 4h


### Removed
#

### Fixed
- Ensuring that code can handle various scenarios in which URLs might fail while still successfully downloading from the working ones.

### Changed

- Update python version to 3.13.1

## [1.0.6] 11-09-2024

### Added

- Docker compose update

### Removed

### Fixed

- Rename DBL project title on the home page

### Changed

- Update python version to 3.13

## [1.0.5] 11-09-2024

### Added

- Docker compose update

### Removed

### Fixed

### Changed

- Update python version to 3.12.7

## [1.0.4] 11-09-2024

### Added
- Set update interval to 6h
- Add new list (SSL IP DBL)

### Removed

### Fixed

### Changed

- Home page update

## [1.0.3] 11-09-2024

### Added
- Update cronjob schedule to 12h

### Removed


### Fixed


### Changed

- Home page update

### Security


## [1.0.2] 11-09-2024

### Added

- Add projecthoneypot.org RSS feed

### Removed

### Fixed

### Changed
- Home page update

### Security

## [1.0.1] 11-09-2024

### Added
- Text update
- Add new Bootstrap icons for the home page

### Removed

### Fixed

### Changed
- Add Bootstrap CDN for icons

### Security

## [1.0.0] 11-09-2024

### Added
- v1.0.0 Day one
- Docker compose for local deployment
- README-Docker.md

### Removed

### Fixed

### Changed
- Upgrade dependencies: Bootstrap CSS CDN 5.3.2 > 5.3.3
- Docker image: python:3.12.5 > 3.12.6

### Security
#
