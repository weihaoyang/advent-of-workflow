# Challenge 01 · The Pneumatic Letter Tube

This Dapr Workflow reads one letter and schedules three activities in order. `extract_wishes` finds catalogue entries in the letter. `check_nice_list` carries those entries forward and adds the score. `assign_gift` uses both values to return the gift assignment. The catalogue and scores are local lookup tables.

## Run locally

Use Dapr CLI and runtime 1.19 or later, Python 3.12, and the [Dapr Dev Dashboard](https://github.com/diagridio/dev-dashboard).

```sh
dapr init
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
dapr run --app-id advent-workflow-01 -- .venv/bin/python workflow.py --stay-running
```

Start the dashboard with `diagrid-dev-dashboard`. Its **Workflows** page shows the completed instance and its **Event History**. The worker prints the instance ID and the JSON output. Pass `--letter path/to/letter.json` to run another input.

## Evidence

- [Dapr Dev Dashboard event history](event-history.png)
- [Dapr workflow output for the supplied letter](workflow-output.json)

The implementation was developed with Codex. The attached evidence comes from a live local run on Dapr OSS 1.19.2 with Dev Dashboard 0.0.32.

[Official challenge and input](https://github.com/diagrid-labs/advent-of-workflow/issues/8)
