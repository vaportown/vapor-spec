# Platform coverage

spec[platform.tier.one-table]
Vapor MUST keep one central matrix of features and platforms, with the evidence for each qualified capability and the requested coverage that still needs a check.
- status: accepted
- source: owner 2026-12-10
- applies: spec, core, tui, mac, ios, browser, web
- evidence: test


## Local controls, paired hosts and Rex

The Mac menu controls idle sleep on the Mac running Vapor. The Linux and Windows terminal footers control the machine running that terminal process. Closing the process releases its request. The display can still turn off. A paired phone reading Sessions does not acquire a sleep request on either device. The [platform inventory](../platforms.json) records the released Mac control and the separately exercised terminal targets.

The host CLI reads power, CPU, memory, disk and network counters on the machine where it runs. Missing hardware readings are unavailable. A remote session can overlap a host reading only when both records belong to that host and cover the same time. The CLI and terminal can display local information before Rex is installed. Creating or reattaching a managed Rex pane requires a usable Rex server and a qualified connection to it. [Host measurements](https://github.com/vaportown/vapor/blob/6cff9e75b83bfde6ad79ceac1004c0aed05bc064/docs/host-health.md)

Mac onboarding offers installation of Rex. Rex distributes Mac and iOS clients and Linux and Windows servers. The Windows desktop client requires enrollment in the vendor alpha. The Linux desktop client is in development. These are separate from the availability of Vapor's terminal and desktop apps. [Rex installation](https://www.superlogical.com/rex/docs/installation)
