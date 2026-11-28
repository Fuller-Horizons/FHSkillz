# jail-flow

It runs a whole job from start to finish by calling four other skills in order.

Part of the **[FHSkillz](../../README.md)** collection. Version 1.2.0.

## What it does

jail-flow is a conductor. It does not do the work itself. It hands the job to four skills, one after another: first everyone agrees what "done" means, then each helper gets clear orders, then the team does the work, and last a separate checker looks at the whole result. Each step has to show proof before the next one starts. If something goes wrong, it sends back only the broken part, and it stops to ask you instead of looping forever.

It works the same way in Claude Code, OpenCode, Codex, claude.ai and ChatGPT. Where a tool can run several helpers at once, it does. Where it can't, it runs them one at a time.

## Use it when

- You have a big job and want it done end to end, with proof at each step.
- You want one checked result, not a pile of separate outputs.

## Don't use it for

- One step on its own — call that skill directly, like [`jail-prompt`](../jail-prompt/) to write briefs or [`jail-verify`](../jail-verify/) to check a result.
- Quick, one-sitting tasks.

## What you get

One verified result (or a clear list of what's stuck and why), a ledger with proof for every stage, and a closing handoff block.

## More

- How it runs on each tool: [references/surfaces.md](references/surfaces.md)
- The parts: [`jail-task-contract`](../jail-task-contract/), [`jail-prompt`](../jail-prompt/), [`jail-orchestrate`](../jail-orchestrate/), [`jail-verify`](../jail-verify/)
