import argparse
import csv
import json
import os
from datetime import datetime
from typing import Any, Dict, List

from ..eval.aggregate import aggregate_metrics
from ..eval.heuristics import unknown_actions, unknown_iocs
from ..eval.metrics_struct import structural_metrics
from ..eval.metrics_text import rouge_l_f1
from .grid import build_grid
from .parser import parse_report
from .render_samples import render_samples
from ..llm.vsellm_adapter import VseLLMAdapter
from ..prompts.loader import render_template
from ..utils.config import load_yaml
from ..utils.jsonl import read_jsonl, write_jsonl
from ..utils.logging import setup_logger


def _sanitize(text: str) -> str:
    return "".join(c if c.isalnum() or c in {"-", "_"} else "_" for c in text)


def _combine_report(report: Dict[str, Any]) -> str:
    parts = [
        report.get("executive_summary", ""),
        report.get("technical_details", ""),
        " ".join(report.get("timeline", []) or []),
        report.get("impact", ""),
        " ".join(report.get("recommendations", []) or []),
    ]
    return "\n".join([p for p in parts if p])


def _write_yaml(path: str, data: Dict[str, Any]) -> None:
    import yaml

    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, sort_keys=False)


def _error_analysis(preds: List[Dict[str, Any]], path: str) -> None:
    errors = [p for p in preds if p.get("error")]
    lines = ["# Error Analysis\n"]
    lines.append(f"Total errors: {len(errors)}\n")
    for row in errors[:50]:
        lines.append(f"- incident_id={row.get('incident_id')} error={row.get('error_message')}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def run_one(config: Dict[str, Any], data_path: str, out_dir: str) -> None:
    provider_name = config["model"].get("provider", "vsellm")
    provider = config["providers"][provider_name]
    prompt = config["prompt"]

    run_name = f"{config.get('run', {}).get('name', 'stage1')}__{config['model']['name']}__{prompt['name']}"
    ts = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    run_dir = os.path.join(out_dir, f"{ts}__{_sanitize(run_name)}")
    os.makedirs(run_dir, exist_ok=True)

    logger = setup_logger("run", os.path.join(run_dir, "logs.txt"))
    logger.info("Starting run %s", run_dir)

    adapter = VseLLMAdapter(
        base_url=provider["base_url"],
        api_key_env=provider.get("api_key_env", "VSELLM_API_KEY"),
        timeout=provider.get("timeout", 60),
        retries=provider.get("retries", 2),
        backoff=provider.get("backoff", 1.5),
    )

    models_snapshot = adapter.list_models()
    VseLLMAdapter.dump_models_snapshot(models_snapshot, os.path.join(run_dir, "models_snapshot.json"))

    resolved = {
        "providers": config["providers"],
        "model": config["model"],
        "prompt": prompt,
        "generation": config.get("generation", {}),
        "run": config.get("run", {}),
    }
    _write_yaml(os.path.join(run_dir, "config.resolved.yaml"), resolved)

    records = read_jsonl(data_path)
    predictions: List[Dict[str, Any]] = []

    for idx, record in enumerate(records):
        context = {
            "ticket_text": record.get("ticket_text", ""),
            "category": record.get("category", ""),
            "severity": record.get("severity", ""),
            "iocs": record.get("iocs", {}),
            "actions_taken": record.get("actions_taken", []),
        }
        prompt_text = render_template(prompt["template"], context)
        messages = []
        system_prompt = config.get("system_prompt")
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt_text})

        resp = adapter.chat(
            model=config["model"]["name"],
            messages=messages,
            temperature=config.get("generation", {}).get("temperature", 0.2),
            max_tokens=config.get("generation", {}).get("max_tokens", 800),
        )

        output_text = resp.get("text", "")
        error_message = resp.get("error")

        parsed_report, meta = parse_report(output_text, prompt.get("format", "markdown"))

        metrics = {}
        try:
            expected = record.get("expected_report", {})
            rouge_exec = rouge_l_f1(
                expected.get("executive_summary", ""), parsed_report.get("executive_summary", "")
            )
            rouge_full = rouge_l_f1(
                _combine_report(expected), _combine_report(parsed_report)
            )
            metrics.update({
                "rouge_l_exec": rouge_exec,
                "rouge_l_full": rouge_full,
            })
        except Exception:
            metrics.update({"rouge_l_exec": 0.0, "rouge_l_full": 0.0})

        metrics.update(structural_metrics(meta, output_text))
        metrics.update({
            "unknown_iocs": unknown_iocs(output_text, record.get("iocs", {})),
            "unknown_actions": unknown_actions(output_text, record.get("actions_taken", [])),
        })

        row = {
            "incident_id": record.get("incident_id"),
            "input": record,
            "output_text": output_text,
            "parsed_report": parsed_report,
            "metrics": metrics,
            "error": bool(error_message),
            "error_message": error_message,
        }
        predictions.append(row)

        if (idx + 1) % 50 == 0:
            logger.info("Processed %s records", idx + 1)

    write_jsonl(os.path.join(run_dir, "predictions.jsonl"), predictions)

    metrics_rows = [p["metrics"] for p in predictions]
    aggregated = aggregate_metrics(metrics_rows)
    aggregated.update({
        "run_name": run_name,
        "model": config["model"]["name"],
        "prompt": prompt["name"],
        "records": len(predictions),
    })

    with open(os.path.join(run_dir, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(aggregated, f, ensure_ascii=False, indent=2)

    with open(os.path.join(run_dir, "metrics.csv"), "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(aggregated.keys()))
        writer.writeheader()
        writer.writerow(aggregated)

    render_samples(predictions, os.path.join(run_dir, "samples.md"), max_samples=config.get("run", {}).get("max_samples", 5))
    _error_analysis(predictions, os.path.join(run_dir, "error_analysis.md"))
    logger.info("Run complete")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--data", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    config = load_yaml(args.config)
    os.makedirs(args.out, exist_ok=True)

    for grid in build_grid(config):
        resolved = dict(config)
        resolved["model"] = grid["model"]
        resolved["prompt"] = grid["prompt"]
        run_one(resolved, args.data, args.out)


if __name__ == "__main__":
    main()
