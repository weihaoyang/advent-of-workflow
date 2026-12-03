# Challenge 02 · Assembly Bay Seven

One Dapr activity makes each toy. The workflow schedules every activity before yielding a single `when_all`, then creates the manifest from the returned results in the order of the input. A defective toy is returned as data. Its weight is excluded from the accepted-toy total.

## Run locally

Use Dapr CLI and runtime 1.19 or later, Python 3.12, and the [Dapr Dev Dashboard](https://github.com/diagridio/dev-dashboard).

```sh
dapr init
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
dapr run --app-id advent-workflow-02 -- .venv/bin/python workflow.py --stay-running
```

Open the completed instance in the Dev Dashboard and inspect Event History. You can use `--crate path/to/crate.json` to run a different input.

## Evidence

The official input completed on Dapr OSS 1.19.2. It counted six toys, accepted five, identified YOYO as defective, and summed the accepted weight to 5,000 grams. The event history shows all six `manufacture` activities were scheduled before the first completion.

- [Dapr Dev Dashboard Event History](event-history.png)
- [Event types in order](event-history.json)
- [Output returned by the running workflow](workflow-output.json)

Codex implemented the workflow and captured the evidence from Dev Dashboard 0.0.32. [Official challenge](https://github.com/diagrid-labs/advent-of-workflow/issues/9)
