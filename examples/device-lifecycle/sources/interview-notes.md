# Larkspur Fleet Services — Current State Assessment Interview Notes

*Fictional interview notes, October 2026. Interviewees are identified by role.*

## INT-CISO — Chief Information Security Officer

- The CEO's annual review of the security program took place in March 2026. Program goals were
  set from contract service levels.
- Quarterly security reports go to the largest transit authority only. Smaller agencies do not
  receive them.
- The obligations register exists. Legal review of two new state privacy laws is still pending.
- Risk objectives exist but targets are informal.
- The leadership team used the four-hour appetite statement when it approved the R-05 treatment.
- The CEO chairs the quarterly risk review.
- Role descriptions with security duties exist for security staff only.
- HR recorded 98% completion of the annual policy acknowledgement in 2026.
- The 2025 policy review slipped; the policy was last updated in 2024 before this year's version.
- All eight risk register entries were re-rated in Q3 2026.

## INT-FLEETOPS — Fleet Operations Manager

- The device inventory is reconciled every week against the telematics platform.
- Firmware versions are tracked for gateways but not for roadside sensors.
- Spare devices kept at depots are not tracked in the inventory.
- Corvane gave notice that the LX-200 gateway would reach end of support on 30 June 2026.
  Replacement is planned but not yet funded.
- Gateways encrypt local storage. Roadside sensors do not support encryption.
- Carrier outages are tracked, but there is no documented dependency map.
- Monthly patches are applied to the LX-300 gateways and RS-40 sensors.
- Restore testing for device services is still being set up.

## INT-SOC — Security Operations Lead

- Device certificates are issued per gateway; every user account is unique.
- Depot technicians share one maintenance account on the roadside sensor configuration tool. It
  has not been reviewed since it was created in 2023.
- All gateway traffic uses mutual TLS 1.3.
- Vendor advisories from Corvane and Pellam are reviewed every week and logged.
- Vulnerability scans cover the gateways. Roadside sensors are not yet scanned (see R-04).
- Log retention was extended to 13 months in 2026.
- Servers run anti-malware; gateways cannot run it.
- Most alerts are triaged within the hour; triage notes are not always written up.
- The plan was activated for the March 2026 carrier outage. Every ticket gets a P1-P4 category.
- Containment is manual today.

## INT-PROCUREMENT — Procurement Manager

- Security terms are checked for new vendors only. Existing contracts are not reviewed.
- The ranked supplier list was reviewed in June 2026.
- Security flow-down clauses are in the cellular carrier contract but not in the sensor vendor
  contract.
