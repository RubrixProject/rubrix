# Public developer preview gates

**Source and Windows developer preview cleared by the owner on 24 December 2026.** Check the release-specific evidence before tagging or distributing binaries. Native game redistribution stays on hold. [Release procedure](../../preview/README.md) · [Required human inspection](../phases/phase-8-review.md) · [Target results](../phases/phase-8.md)

## Owner and legal

- [x] Record the owner's [license direction](../decisions/0036-preview-licensing.md), apply the core, SDK, example and documentation terms, include notices and retain registry publication restrictions.
- [x] Owner confirmed clearance of the name and marks. See [screening background](licensing-preview.md).
- [x] Owner confirmed source and Windows preview redistribution clearance, including third-party components. Supply notices and corresponding source. **Hold native game redistribution** pending the separate linking exception. No proprietary linking exemption is asserted.
- [x] Complete Phase 4 certificate, pinning and return-secret review, Phase 6 Windows isolation and unsafe code review, Phase 7 loading, provisioning, signing, permissions, trusted helpers and association review. Recheck sensitive deltas. A sign-off or green test alone cannot close these.
- [x] A dedicated local creator identity signed Tideball 1 twice with identical output. Rehearsal keys are disposable. No private signing key is committed or included in downloads.
- [ ] The owner should verify an offline backup and designate a trusted recovery custodian. Do not send key material over chat.

## Sources and operations

- [x] Implement the single rubrix entry point, six independent components and shared community material. No project registry or official service required to play.
- [x] Inspect local histories and binary classes. Review the [audit procedure](../../preview/README.md) before publishing separate histories. The research record remains local.
- [ ] Review the final staged trees, identity and provenance mapping. Confirm no secrets, private configuration, internal-only instructions, unrelated history or generated storage. Recheck every reachable commit including tags before push.
- [x] The owner created RubrixProject on GitHub Free and authorized administration. Default member access is none. GitHub-owned Actions use full commit pins.
- [ ] Verify the original avatar and organization pins in the public view. Validate reporting and branch and tag protections per repository.
- [ ] Verify on a fresh machine, run GitHub Actions on the actual public repositories, test a fork and downstream update PR, resolve failures, verify every public link and attempt a rollback. Use the reviewed main lock only.
- [ ] Rebuild and compare final signed game, unsigned programs, licences, source archives, checksums and installation guide. Smoke-test the GitHub-hosted files after upload.

## People and hardware

- [ ] Complete earlier desktop, authoring, two-PC and disconnected LAN sessions. Collect independent evidence for the three creators and 16 participants. Record limitations honestly. No rentals or spending authorized.
- [ ] Low-end integrated graphics, other vendors and the Roblox comparison remain untested. No non-Windows isolation support claim.
- [ ] Record the Phase 8 owner decision before beginning the [separate reviews](../phases/phase-9.md).

Hub accounts, privacy and moderation policy, payment rules, website, sponsorship and marketing belong to later work. No website or additional services are required here.
