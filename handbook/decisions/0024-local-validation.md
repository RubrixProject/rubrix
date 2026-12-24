# D-0024: Checks run on the developer's computer

**Status:** replaced by [D-0037](0037-public-workspace.md) for the developer preview. **Applies to:** all repositories.

**Decision.** No GitHub Actions and no hosted CI. `dev check` and `dev test` look only at what changed. `dev verify` checks everything and runs before milestones. Two Git hooks catch secrets, private data and a missing sign-off.

**Why.** One developer and several agents on one computer get results faster locally, at no cost, without a network.

**Reconsider when.** Outside contributors appear, or Linux and macOS need regular checks. The commands are the same everywhere, so hosted CI would only call `dev verify`.
