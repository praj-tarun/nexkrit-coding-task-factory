"""The OpenAI adapter (with a fake transport: no network), the price table and the spending cap."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from task_factory.agents.loop import run_agent
from task_factory.agents.tools import Toolbox
from task_factory.config import load_env_file
from task_factory.ledger import Budget, BudgetExceeded, Ledger
from task_factory.llm.client import ModelError, Reply, ScriptedClient, ToolCall, ToolSpec, Usage
from task_factory.llm.openai_client import OpenAIClient
from task_factory.llm.prices import cost_usd

TOOL = ToolSpec("add", "Add.", {"type": "object", "properties": {"a": {"type": "integer"}}, "required": ["a"]})
CALL_ITEMS = [{"type": "reasoning", "id": "rs_1", "encrypted_content": "xxx"},
              {"type": "function_call", "id": "fc_1", "call_id": "call_1", "name": "add", "arguments": '{"a": 2}'}]


def answer(output, used_in=1000, cached=400, used_out=50, status="completed"):
    return 200, json.dumps({"status": status, "output": output, "incomplete_details": {"reason": "max_output_tokens"},
                            "usage": {"input_tokens": used_in, "output_tokens": used_out,
                                      "input_tokens_details": {"cached_tokens": cached}}})


class FakeTransport:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.bodies: list[dict] = []

    def __call__(self, url, headers, body, timeout):
        self.bodies.append(json.loads(body))
        self.headers = headers
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


class OpenAIAdapterTests(unittest.TestCase):
    def client(self, *responses, **options):
        self.transport = FakeTransport(*responses)
        return OpenAIClient("gpt-6-luna", "sk-test", transport=self.transport, retries=2, **options)

    def test_tool_call_reply_and_cost(self):
        client = self.client(answer(CALL_ITEMS), effort="low")
        reply = client.chat("be brief", [{"role": "user", "content": "add"}], [TOOL], 500)
        self.assertEqual(reply.tool_calls, (ToolCall("call_1", "add", {"a": 2}),))
        self.assertEqual(reply.raw, CALL_ITEMS)
        # 600 fresh input tokens at $0.10, 400 cached at $0.01, 50 output at $0.50, per million
        self.assertEqual(reply.usage, Usage(1000, 50, 0.000089, 400))
        body = self.transport.bodies[0]
        self.assertEqual(body["instructions"], "be brief")
        self.assertEqual(body["max_output_tokens"], 500)
        self.assertFalse(body["store"])
        self.assertEqual(body["reasoning"], {"effort": "low"})
        self.assertEqual(body["tools"][0]["name"], "add")
        self.assertEqual(self.transport.headers["Authorization"], "Bearer sk-test")

    def test_the_models_own_items_are_sent_back_with_the_tool_result(self):
        client = self.client(answer([{"type": "message", "content": [{"type": "output_text", "text": "4"}]}]))
        messages = [{"role": "user", "content": "add"},
                    {"role": "assistant", "content": "", "tool_calls": [ToolCall("call_1", "add", {"a": 2})], "raw": CALL_ITEMS},
                    {"role": "tool", "tool_call_id": "call_1", "content": "4"}]
        self.assertEqual(client.chat("s", messages, [TOOL]).text, "4")
        self.assertEqual(self.transport.bodies[0]["input"], [
            {"role": "user", "content": "add"}, *CALL_ITEMS,
            {"type": "function_call_output", "call_id": "call_1", "output": "4"}])

    def test_an_assistant_turn_from_another_vendor_is_rebuilt(self):
        items = OpenAIClient._items([{"role": "assistant", "content": "ok", "tool_calls": [ToolCall("c9", "add", {"a": 1})]}])
        self.assertEqual(items, [{"role": "assistant", "content": "ok"},
                                 {"type": "function_call", "call_id": "c9", "name": "add", "arguments": '{"a": 1}'}])

    def test_a_busy_service_is_retried_and_a_refusal_is_not(self):
        client = self.client((429, "slow down"), answer([]))
        client.chat("s", [{"role": "user", "content": "x"}])
        self.assertEqual(len(self.transport.bodies), 2)
        client = self.client((400, '{"error": "bad request"}'), answer([]))
        with self.assertRaisesRegex(ModelError, "HTTP 400"):
            client.chat("s", [{"role": "user", "content": "x"}])
        self.assertEqual(len(self.transport.bodies), 1)

    def test_a_cut_off_reply_says_so_and_bad_arguments_do_not_crash(self):
        client = self.client(answer([], status="incomplete"))
        self.assertIn("reply cut off: max_output_tokens", client.chat("s", [{"role": "user", "content": "x"}]).text)
        client = self.client(answer([{"type": "function_call", "call_id": "c", "name": "add", "arguments": "{not json"}]))
        call = client.chat("s", [{"role": "user", "content": "x"}]).tool_calls[0]
        self.assertIn("_unreadable_arguments", call.arguments)

    def test_a_model_without_a_price_and_an_over_long_request_are_refused(self):
        with self.assertRaisesRegex(KeyError, "no price on file"):
            OpenAIClient("some-new-model", "sk-test")
        client = self.client(answer([]))
        with self.assertRaisesRegex(ModelError, "too long"):
            client.chat("s", [{"role": "user", "content": "x" * 900_000}])
        self.assertEqual(self.transport.bodies, [])

    def test_worst_case_is_above_the_real_cost(self):
        client = self.client(answer([]))
        messages = [{"role": "user", "content": "word " * 3000}]  # about 3,000 tokens
        worst = client.worst_case_cost("s", messages, [TOOL], 2000)
        self.assertGreater(worst, cost_usd("gpt-6-luna", 3000, 2000))


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.root = self.dir / "repo"
        self.root.mkdir()
        (self.root / "a.py").write_text("x = 1\n")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)

    def test_the_cap_counts_everything_ever_recorded(self):
        path = self.dir / "ledger.jsonl"
        Ledger(path).model_call("t", "r", "m", Usage(10, 10, 1.5), 1.0)
        budget = Budget(2.0, Ledger(path))  # a new process reading the same file
        self.assertEqual(budget.remaining, 0.5)
        budget.allow(0.5)
        with self.assertRaises(BudgetExceeded):
            budget.allow(0.51)

    def test_the_agent_stops_before_a_call_that_could_pass_the_cap(self):
        class Costly(ScriptedClient):
            def worst_case_cost(self, *args, **kwargs):
                return 0.6

        client = Costly([Reply("", (ToolCall("1", "read_file", {"path": "a.py"}),), Usage(10, 10, 0.5))] * 5)
        budget = Budget(1.0, Ledger(self.dir / "ledger.jsonl"))
        result = run_agent(client, "s", "go", Toolbox(self.root), budget=budget, role="r", task_id="t")
        self.assertEqual(result.stop_reason, "budget")
        self.assertEqual(len(client.calls), 1)  # the second call could have reached $1.10
        self.assertEqual(budget.ledger.spent(), 0.5)

    def test_a_failed_call_is_counted_at_its_highest_possible_cost(self):
        class Failing(ScriptedClient):
            def worst_case_cost(self, *args, **kwargs):
                return 0.2

            def chat(self, *args, **kwargs):
                raise ModelError("no answer")

        budget = Budget(1.0, Ledger())
        result = run_agent(Failing([]), "s", "go", Toolbox(self.root), budget=budget)
        self.assertEqual(result.stop_reason, "model_error")
        self.assertEqual(budget.ledger.spent(), 0.2)

    def test_a_dropped_connection_is_retried_and_each_failure_is_counted(self):
        from task_factory.agents import loop

        class Dropping(ScriptedClient):
            drops = 2

            def worst_case_cost(self, *args, **kwargs):
                return 0.1

            def chat(self, *args, **kwargs):
                if self.drops:
                    self.drops -= 1
                    raise ModelError("connection reset", transient=True)
                return super().chat(*args, **kwargs)

        self.addCleanup(setattr, loop, "RETRY_WAIT_S", loop.RETRY_WAIT_S)
        loop.RETRY_WAIT_S = 0
        client = Dropping([Reply("", (ToolCall("1", "finish", {"summary": "done"}),), Usage(10, 10, 0.05))])
        budget = Budget(1.0, Ledger())
        result = run_agent(client, "s", "go", Toolbox(self.root), budget=budget)
        self.assertEqual(result.stop_reason, "finish")
        self.assertEqual(budget.ledger.spent(), 0.25)  # two failures at $0.10 each, then the real call

    def test_env_file_does_not_override_the_environment(self):
        env = self.dir / ".env"
        env.write_text("# comment\nTF_TEST_A=from-file\nTF_TEST_B='quoted'\n")
        os.environ["TF_TEST_A"] = "already-set"
        self.addCleanup(os.environ.pop, "TF_TEST_A", None)
        self.addCleanup(os.environ.pop, "TF_TEST_B", None)
        load_env_file(env)
        self.assertEqual(os.environ["TF_TEST_A"], "already-set")
        self.assertEqual(os.environ["TF_TEST_B"], "quoted")


if __name__ == "__main__":
    unittest.main()
