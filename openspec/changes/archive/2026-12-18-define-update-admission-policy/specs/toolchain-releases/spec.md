# Spec Delta

## MODIFIED Requirements

### Requirement: Current upstream pins at release
At release time each kit SHALL pin the newest patch release of each upstream component's declared release line that the update admission policy admits, and for image sources the newest admitted digest, with checksums or digests verified for both architectures.

#### Scenario: Newer patch on the same line
- **WHEN** a kit pins Go 1.27.4, and upstream publishes 1.27.5, which the release's update check admits
- **THEN** the kit is updated to 1.27.5 before tagging

#### Scenario: Newer patch not yet admitted
- **WHEN** a kit pins Go 1.27.4, and 1.27.5 is 20 hours old at the release's update check
- **THEN** the kit keeps 1.27.4
- **AND** the record states when 1.27.5 can become a candidate

#### Scenario: Newer release outside the line
- **WHEN** PowerShell pins the 7.6 LTS line and upstream publishes 7.7.1
- **THEN** the kit keeps the latest 7.6 release
