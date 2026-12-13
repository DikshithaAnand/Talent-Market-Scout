import argparse
import json
import uuid
from pathlib import Path
from dotenv import load_dotenv
from langgraph.types import Command
from agent.graph import build_graph, to_markdown


def main():
    load_dotenv()
    ap = argparse.ArgumentParser()
    for name in ("role", "location", "details", "seniority", "work-mode", "currency"):
        ap.add_argument(f"--{name}", default="")
    ap.add_argument("--approve-plan", action="store_true")
    ap.add_argument("--out", default="samples/latest")
    args = vars(ap.parse_args())
    approve, out = args.pop("approve_plan"), Path(args.pop("out"))

    graph = build_graph()
    config = {"configurable": {"thread_id": str(uuid.uuid4())}, "max_concurrency": 2}
    result = graph.invoke({"request": args, "approve_plan": approve}, config)
    while "__interrupt__" in result:
        ask = result["__interrupt__"][0].value
        if ask["type"] == "clarify":
            print("\n" + "\n".join(f"- {q}" for q in ask["questions"]))
        else:
            print("\nPlan:", ask["plan"], "\nPress Enter to approve, or type new titles (comma separated).")
        result = graph.invoke(Command(resume=input("> ")), config)

    out.mkdir(parents=True, exist_ok=True)
    markdown = to_markdown(result["brief"])
    (out / "brief.json").write_text(json.dumps(result["brief"], indent=2), encoding="utf-8")
    (out / "brief.md").write_text(markdown, encoding="utf-8")
    print(markdown, f"\nSaved to {out}/")


if __name__ == "__main__":
    main()
