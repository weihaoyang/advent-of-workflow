"""Build a crate manifest with parallel Dapr Workflow activities."""

import argparse
import json
from pathlib import Path
import signal
from threading import Event

from dapr.ext.workflow import DaprWorkflowClient, WorkflowRuntime, when_all


CATALOGUE = {
    "TRAIN": (1200, False),
    "DOLL": (450, False),
    "KITE": (300, False),
    "ROBOT": (2100, False),
    "DRUM": (950, False),
    "BLOCKS": (600, False),
    "PUZZLE": (350, False),
    "YOYO": (80, True),
}


def manufacture(_context, code):
    weight, defective = CATALOGUE.get(code, (0, True))
    return {"code": code, "weightGrams": weight, "defective": defective}


def assembly_bay_seven(context, crate):
    jobs = [context.call_activity(manufacture, input=code) for code in crate["toys"]]
    results = yield when_all(jobs)
    accepted = [item for item in results if not item["defective"]]
    return {
        "crateId": crate["crateId"],
        "totalToys": len(results),
        "builtToys": len(accepted),
        "defectiveToys": [item["code"] for item in results if item["defective"]],
        "totalWeightGrams": sum(item["weightGrams"] for item in accepted),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crate", type=Path, default=Path(__file__).with_name("crate.json"))
    parser.add_argument("--instance-id")
    parser.add_argument("--stay-running", action="store_true")
    args = parser.parse_args()
    crate = json.loads(args.crate.read_text(encoding="utf-8"))
    runtime = WorkflowRuntime()
    runtime.register_workflow(assembly_bay_seven)
    runtime.register_activity(manufacture)
    runtime.start()
    try:
        client = DaprWorkflowClient()
        instance_id = client.schedule_new_workflow(
            workflow=assembly_bay_seven, input=crate, instance_id=args.instance_id,
        )
        print(f"Workflow instance {instance_id}", flush=True)
        state = client.wait_for_workflow_completion(instance_id, timeout_in_seconds=30)
        if state is None or state.runtime_status.name != "COMPLETED":
            raise RuntimeError(f"Workflow did not complete: {state}")
        print(json.dumps(json.loads(state.serialized_output), indent=2), flush=True)
        if args.stay_running:
            stopped = Event()
            signal.signal(signal.SIGINT, lambda *_: stopped.set())
            signal.signal(signal.SIGTERM, lambda *_: stopped.set())
            stopped.wait()
    finally:
        runtime.shutdown()


if __name__ == "__main__":
    main()
