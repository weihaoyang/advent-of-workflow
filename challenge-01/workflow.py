"""Read a letter and assign a gift through three sequential Dapr activities."""

import argparse
import json
from pathlib import Path
import re
import signal
import threading

from dapr.ext.workflow import DaprWorkflowClient, WorkflowRuntime


CATALOGUE = (
    ("bicycle", "BIK"),
    ("chemistry set", "CHM"),
    ("kite", "KIT"),
    ("puppy", "PUP"),
)
NICE_LIST = {"Ada": 92, "Bo": 50, "Cy": 31}


def extract_wishes(_context, letter):
    text = letter["text"].casefold()
    wishes = [code for keyword, code in CATALOGUE if keyword in text]
    return {"letterId": letter["letterId"], "child": letter["child"], "wishes": wishes}


def check_nice_list(_context, extracted):
    return {**extracted, "niceScore": NICE_LIST[extracted["child"]]}


def assign_gift(_context, scored):
    digits = "".join(re.findall(r"[0-9]", scored["letterId"]))
    if not digits:
        raise ValueError("The letter ID must contain at least one digit")
    wishes = scored["wishes"]
    score = scored["niceScore"]
    if score >= 70:
        if not wishes:
            raise ValueError("A qualifying letter must contain a wish from the catalogue")
        gift = f"GIFT-{wishes[0]}-{digits}"
    else:
        gift = f"COAL-{digits}"
    return {"child": scored["child"], "wishes": wishes, "niceScore": score, "giftCode": gift}


def pneumatic_letter_tube(context, letter):
    extracted = yield context.call_activity(extract_wishes, input=letter)
    scored = yield context.call_activity(check_nice_list, input=extracted)
    return (yield context.call_activity(assign_gift, input=scored))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--letter", type=Path, default=Path(__file__).with_name("letter.json"))
    parser.add_argument("--instance-id")
    parser.add_argument("--stay-running", action="store_true", help="Keep the worker available for dashboard inspection")
    args = parser.parse_args()
    letter = json.loads(args.letter.read_text(encoding="utf-8"))
    runtime = WorkflowRuntime()
    runtime.register_workflow(pneumatic_letter_tube)
    runtime.register_activity(extract_wishes)
    runtime.register_activity(check_nice_list)
    runtime.register_activity(assign_gift)
    runtime.start()
    try:
        client = DaprWorkflowClient()
        instance_id = client.schedule_new_workflow(
            workflow=pneumatic_letter_tube, input=letter, instance_id=args.instance_id,
        )
        print(f"Workflow instance {instance_id}", flush=True)
        state = client.wait_for_workflow_completion(instance_id, timeout_in_seconds=30)
        if state is None or state.runtime_status.name != "COMPLETED":
            raise RuntimeError(f"Workflow did not complete: {state}")
        print(json.dumps(json.loads(state.serialized_output), indent=2), flush=True)
        if args.stay_running:
            stopped = threading.Event()
            signal.signal(signal.SIGINT, lambda *_: stopped.set())
            signal.signal(signal.SIGTERM, lambda *_: stopped.set())
            stopped.wait()
    finally:
        runtime.shutdown()


if __name__ == "__main__":
    main()
