"""Build the importable n8n workflow file n8n/city-classifier-workflow.json.

The prompt is copied from docs/02-prompt.md, so the documented prompt and the
prompt used by n8n are always identical.

Usage:  python scripts/build_workflow.py
"""
import json
import re
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
PROMPT_DOC = PROJECT_DIR / "docs" / "02-prompt.md"
OUTPUT_FILE = PROJECT_DIR / "n8n" / "city-classifier-workflow.json"

CITIES_DIR = (Path.home() / ".n8n-files" / "cities").as_posix()
MODEL = "nvidia/nemotron-3.5-lightning:free"
OPENROUTER_CREDENTIAL = {"id": "mAdW9pH6kZkTLBjI", "name": "OpenRouter account"}

CLASSES = [
    "very_student_friendly",
    "partly_student_friendly",
    "hardly_student_friendly",
    "not_student_friendly",
    "insufficient_information",
]
FALLBACK_CLASS = "needs_review"


def read_prompt() -> str:
    doc = PROMPT_DOC.read_text(encoding="utf-8")
    match = re.search(r"## Prompt text\s+```text\n(.*?)\n```", doc, re.S)
    if not match:
        raise SystemExit(f"No prompt found in {PROMPT_DOC}")
    return match.group(1)


def node(name, node_type, version, position, parameters, **extra):
    return {
        "parameters": parameters,
        "type": node_type,
        "typeVersion": version,
        "position": position,
        "id": re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"),
        "name": name,
        **extra,
    }


def switch_rule(label):
    return {
        "conditions": {
            "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2},
            "conditions": [
                {
                    "id": f"rule-{label}",
                    "leftValue": "={{ $json.model_class }}",
                    "rightValue": label,
                    "operator": {"type": "string", "operation": "equals"},
                }
            ],
            "combinator": "and",
        },
        "renameOutput": True,
        "outputKey": label,
    }


def save_node(label, y):
    return node(
        f"Save to {label}",
        "n8n-nodes-base.readWriteFile",
        1.1,
        [1700, y],
        {
            "operation": "write",
            "fileName": f"={CITIES_DIR}/{label}/{{{{ $json.fileName }}}}",
            "options": {},
        },
    )


def build() -> dict:
    class_regex = "|".join(CLASSES)
    nodes = [
        node("Start (Execute workflow)", "n8n-nodes-base.manualTrigger", 1, [0, 300], {}),
        node(
            "Read PDFs from inbox",
            "n8n-nodes-base.readWriteFile",
            1.1,
            [220, 300],
            {"fileSelector": f"{CITIES_DIR}/inbox/*.pdf", "options": {}},
        ),
        node(
            "Extract text from PDF",
            "n8n-nodes-base.extractFromFile",
            1.1,
            [440, 460],
            {"operation": "pdf", "options": {}},
        ),
        node(
            "Classify city (LLM)",
            "@n8n/n8n-nodes-langchain.chainLlm",
            1.9,
            [660, 460],
            {
                "promptType": "define",
                "text": "=" + read_prompt(),
                "batching": {"batchSize": 1, "delayBetweenBatches": 3000},
            },
            retryOnFail=True,
            maxTries=3,
            waitBetweenTries=5000,
            onError="continueRegularOutput",
        ),
        node(
            "OpenRouter Chat Model",
            "@n8n/n8n-nodes-langchain.lmChatOpenRouter",
            1,
            [660, 680],
            {"model": MODEL, "options": {"temperature": 0}},
            credentials={"openRouterApi": OPENROUTER_CREDENTIAL},
        ),
        node(
            "Merge PDF and answer",
            "n8n-nodes-base.merge",
            3.2,
            [900, 300],
            {"mode": "combine", "combineBy": "combineByPosition", "options": {}},
        ),
        node(
            "Edit Fields (keep class and file name)",
            "n8n-nodes-base.set",
            3.4,
            [1120, 300],
            {
                "assignments": {
                    "assignments": [
                        {
                            "id": "city",
                            "name": "city",
                            "value": "={{ $json.fileName.split('_')[0].charAt(0).toUpperCase() + $json.fileName.split('_')[0].slice(1) }}",
                            "type": "string",
                        },
                        {
                            "id": "model-class",
                            "name": "model_class",
                            "value": f"={{{{ (String($json.text || '').toLowerCase().match(/{class_regex}/g) || ['{FALLBACK_CLASS}']).pop() }}}}",
                            "type": "string",
                        },
                        {
                            "id": "model-answer",
                            "name": "model_answer",
                            "value": "={{ $json.text ? $json.text.trim() : 'ERROR: ' + ($json.error || 'no answer from the model') }}",
                            "type": "string",
                        },
                    ]
                },
                "includeOtherFields": True,
                "include": "selected",
                "includeFields": "fileName",
                "options": {"stripBinary": False},
            },
        ),
        node(
            "Switch by class",
            "n8n-nodes-base.switch",
            3.2,
            [1360, 300],
            {
                "rules": {"values": [switch_rule(label) for label in CLASSES]},
                "options": {"fallbackOutput": "extra", "renameFallbackOutput": FALLBACK_CLASS},
            },
        ),
        node(
            "Convert results to CSV",
            "n8n-nodes-base.convertToFile",
            1.1,
            [1360, 760],
            {"operation": "csv", "options": {"fileName": "classification_results.csv"}},
        ),
        node(
            "Save results table",
            "n8n-nodes-base.readWriteFile",
            1.1,
            [1700, 760],
            {
                "operation": "write",
                "fileName": f"{CITIES_DIR}/results/classification_results.csv",
                "options": {},
            },
        ),
    ]
    save_nodes = [save_node(label, -100 + i * 140) for i, label in enumerate(CLASSES + [FALLBACK_CLASS])]
    nodes += save_nodes

    def to(name, index=0):
        return {"node": name, "type": "main", "index": index}

    connections = {
        "Start (Execute workflow)": {"main": [[to("Read PDFs from inbox")]]},
        "Read PDFs from inbox": {"main": [[to("Merge PDF and answer", 0), to("Extract text from PDF")]]},
        "Extract text from PDF": {"main": [[to("Classify city (LLM)")]]},
        "Classify city (LLM)": {"main": [[to("Merge PDF and answer", 1)]]},
        "OpenRouter Chat Model": {
            "ai_languageModel": [[{"node": "Classify city (LLM)", "type": "ai_languageModel", "index": 0}]]
        },
        "Merge PDF and answer": {"main": [[to("Edit Fields (keep class and file name)")]]},
        "Edit Fields (keep class and file name)": {"main": [[to("Switch by class"), to("Convert results to CSV")]]},
        "Switch by class": {"main": [[to(n["name"])] for n in save_nodes]},
        "Convert results to CSV": {"main": [[to("Save results table")]]},
    }

    return {
        "id": "cityClassifierEN",
        "name": "City Student-Friendliness Classifier (English)",
        "nodes": nodes,
        "connections": connections,
        "pinData": {},
        "active": False,
        "settings": {"executionOrder": "v1"},
        "tags": [],
    }


def main() -> None:
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(build(), indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"written {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
