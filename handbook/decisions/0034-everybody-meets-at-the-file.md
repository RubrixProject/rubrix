# D-0034: Everybody who works on a project meets at its source file

**Status:** accepted. **Evidence:** [measured](../evidence.md#rubrix-studio-phase-6), and tests with an agent at an open project. **Applies to:** studio. Answers a question of [Phase 6](../phases/phase-6.md) and follows [D-0014](0014-one-authoring-core.md) and [D-0032](0032-authoring.md).

**Decision.** Studio, the command line and agents each have an editor of the shared library in memory. There is no server between them. They meet at `project.json`:

- Whoever saves needs the writer lock and must know the current revision. The history lies beside the file and belongs to all.
- Studio notes every step in a journal at once, and saves the whole file a moment later on another thread. Nobody waits for the disk, and a program that ends in the middle loses nothing.
- When somebody else has saved, Studio takes the change over as one step with its name, puts its own newer steps on top, says what has happened and offers to undo it. If both changed the same record, the open editor wins. That is a step which can be undone, and Studio says so and offers the other version.
- An agent looks before each request whether somebody has saved, or Studio has noted a step. So it also knows what a person did a moment ago.
- One Studio per project. A lock refuses the second.

**Why.** An agent keeps working when Studio is closed, and Studio when no agent is there. Rights stay where they are: an agent has those that somebody gave its own process, and Studio cannot widen them by accident. Nothing new listens on the computer. The same tests as for two command lines apply.

**Rejected.** A live connection from agents into Studio: a protocol, a second place for rights, and nothing works when the window is closed. A service that owns the project: one more process that can hang or be of the wrong version. Asking before every outside change: an agent makes hundreds.

**Trade-off.** An outside change needs one save and one reading of the whole file, a second or less at 100,000 objects. Studio and an agent do not see what the other has only begun.

**Reconsider when.** Several people edit one project at the same time, or a project takes longer than a few seconds to save.
