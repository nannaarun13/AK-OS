import json
import os


WORKFLOW_DIR = "automation/workflows/saved"

os.makedirs(

    WORKFLOW_DIR,
    exist_ok=True

)


class WorkflowEngine:

    def save_workflow(

        self,
        name,
        actions

    ):

        path = (

            f"{WORKFLOW_DIR}/"
            f"{name}.json"
        )

        with open(

            path,
            "w",
            encoding="utf-8"

        ) as f:

            json.dump(

                actions,
                f,
                indent=4

            )

        return f"Workflow saved:\n{name}"

    def load_workflow(

        self,
        name

    ):

        path = (

            f"{WORKFLOW_DIR}/"
            f"{name}.json"
        )

        if not os.path.exists(path):

            return None

        with open(

            path,
            "r",
            encoding="utf-8"

        ) as f:

            return json.load(f)


try:
    from core.lazy import LazyProxy

    def _make_workflow_engine():
        from automation.workflows.workflow_engine import WorkflowEngine as _W
        return _W()

    workflow_engine = LazyProxy(_make_workflow_engine)
except Exception:
    workflow_engine = WorkflowEngine()