
import json
from datetime import datetime, timezone
from pathlib import Path

from app.ai_agent import ask_ai_with_trace, MODEL


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "real_model_cases.json"
REPORT_PATH = BASE_DIR / "evaluation_report.json"


def load_dataset():
    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_case(case):

    result = {
        "id": case["id"],
        "question": case["question"],
        "checks": {},
        "passed": False,
        "error": None
    }

    try:
        trace = ask_ai_with_trace(case["question"])

        expected_tool_called = case["expected_tool_called"]

        # Check 1: Tool invocation decision
        tool_decision_passed = (
            trace["tool_called"] == expected_tool_called
        )

        result["checks"]["tool_decision"] = tool_decision_passed

        # Check 2: Tool name
        if expected_tool_called:
            tool_name_passed = (
                trace["tool_name"] == case["expected_tool_name"]
            )

            result["checks"]["tool_name"] = tool_name_passed

            # Check 3: Argument correctness
            actual_order_id = trace["tool_arguments"]["order_id"]

            argument_passed = (
                actual_order_id == case["expected_order_id"]
            )

            result["checks"]["argument_accuracy"] = argument_passed

            tool_result = trace["tool_result"]

            # Check 4: Business result
            if "expected_order_status" in case:

                result_passed = (
                    tool_result.get("success") is True
                    and tool_result.get("data", {}).get("status")
                    == case["expected_order_status"]
                )

            elif "expected_error" in case:

                result_passed = (
                    tool_result.get("success") is False
                    and tool_result.get("error")
                    == case["expected_error"]
                )

            else:
                result_passed = True

            result["checks"]["business_result"] = result_passed

        # Check 5: Final response exists
        response = trace["final_response"]

        response_passed = (
            isinstance(response, str)
            and len(response.strip()) > 0
        )

        result["checks"]["final_response"] = response_passed

        result["final_response"] = response

        result["tool_arguments"] = trace["tool_arguments"]
        result["tool_result"] = trace["tool_result"]

        result["passed"] = all(result["checks"].values())

    except Exception as exc:

        result["error"] = str(exc)
        result["passed"] = False

    return result


def main():

    dataset = load_dataset()

    results = []

    print("\n========== REAL MODEL EVALUATION ==========")
    print(f"Model: {MODEL}")
    print(f"Test cases: {len(dataset)}")

    for case in dataset:

        print(f"\nExecuting {case['id']}: {case['question']}")

        result = evaluate_case(case)

        results.append(result)

        status = "PASS" if result["passed"] else "FAIL"

        print(f"Result: {status}")

        if result["error"]:
            print(f"Error: {result['error']}")

    total = len(results)
    passed = sum(1 for item in results if item["passed"])
    failed = total - passed

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "model": MODEL,
        "total_cases": total,
        "passed": passed,
        "failed": failed,
        "pass_rate_percent": round(
            passed / total * 100, 2
        ) if total else 0,
        "results": results
    }

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Total: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Pass rate: {report['pass_rate_percent']}%")
    print(f"Report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
