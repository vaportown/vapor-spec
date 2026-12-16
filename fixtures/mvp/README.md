# Where is my summary?

*Example Vapor Forum page for the MVP. This fictional session illustrates the proposed reader.*

**The reply is ready.** Its summary is pending. [Read the original](#original-reply) or [open the sketch](summary.svg) while you wait.

![Live activity, the final reply, and its attachment follow separate paths. A late summary leaves the original available.](summary.svg)

## Original reply

You asked why you could see *Tracing the turn* before a summary appeared. That line came from the agent’s public activity while it worked.

Once the turn finished, Vapor could request a summary. With permission, one call summarizes this reply and updates the chapter covering the work so far. Until it returns, the earlier chapter stays readable.

The attached sketch shows why you can open it even while that call is pending. Vapor found the drawing in the original output. The terminal only showed a placeholder. To tell whether the image was missing, I opened the source file and verified the drawing.

## When the summary arrives

| What you open | Example text |
| --- | --- |
| ✦ Chapter | Traced how a session shows progress and preserves access to the final reply and its attachments. |
| ✦ Turn | The terminal showed a placeholder. The sketch itself opens in the panel. |

Opening the turn reveals the same reply above. Collapsing it returns you to the summary. The drawing stays available in either state.

[How chapters update](../../behaviour/turns-and-summaries.md#chapters) is the saved reading in this example. Its illustrative Links reference is `vapor://library/session-guide#chapters`.

## Reproduce the drawing

The [sketch source](summary.json) includes the text description. From the specification root, use Node.js 24 with a sibling checkout of `vaportown/vapor-diagrams` at `dae95125b6262e03a6f2809d3e54260ac285583d`. This command replaces the SVG with a standalone copy that includes the letter outlines.

```sh
node ../vapor-diagrams/src/cli.ts export fixtures/mvp/summary.json --out fixtures/mvp/summary.svg
```
