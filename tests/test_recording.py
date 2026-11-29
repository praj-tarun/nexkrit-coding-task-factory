"""Recording a role's replies and playing them back (`task-factory demo --record / --replay`). No docker needed."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from task_factory.agents.loop import run_agent
from task_factory.agents.tools import Toolbox
from task_factory.llm.client import ModelError, Reply, ScriptedClient, ToolCall, Usage
from task_factory.llm.recording import RecordingClient, ReplayClient, reply_from_dict, reply_to_dict


def reply(text="", *calls, cost=0.002):
    return Reply(text, tuple(calls), Usage(120, 30, cost, 20), raw=[{"type": "vendor-only"}])


class RecordingTests(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.path = self.dir / "proposer.jsonl"

    def test_a_reply_survives_the_round_trip_without_its_cost_or_raw_output(self):
        original = reply("hello", ToolCall("c1", "read_file", {"path": "a.py"}))
        back = reply_from_dict(reply_to_dict(original))
        self.assertEqual((back.text, back.tool_calls), (original.text, original.tool_calls))
        self.assertEqual((back.usage.input_tokens, back.usage.output_tokens, back.usage.cached_tokens), (120, 30, 20))
        self.assertEqual(back.usage.cost_usd, 0.0)  # playing it back costs nothing
        self.assertIsNone(back.raw)
        self.assertEqual(reply_from_dict(reply_to_dict(original), keep_cost=True).usage.cost_usd, 0.002)

    def test_recorded_replies_play_back_in_order_and_then_run_out_as_a_model_error(self):
        live = ScriptedClient([reply("one"), reply("two")], "m-live")
        rec = RecordingClient(live, self.path)
        self.assertEqual(rec.model, "m-live")
        self.assertEqual([rec.chat("s", [{"role": "user", "content": q}]).text for q in "ab"], ["one", "two"])

        play = ReplayClient(self.path, "m-live (replay)")
        self.assertEqual(play.model, "m-live (replay)")
        self.assertEqual(play.worst_case_cost("s", []), 0.0)
        # A replay ignores the question: the order of the calls is what matches.
        self.assertEqual([play.chat("other", [{"role": "user", "content": "x"}]).text for _ in range(2)], ["one", "two"])
        with self.assertRaises(ModelError):
            play.chat("s", [])

    def test_a_new_recording_replaces_an_old_one(self):
        RecordingClient(ScriptedClient([reply("old")]), self.path).chat("s", [])
        RecordingClient(ScriptedClient([reply("new")]), self.path).chat("s", [])
        self.assertEqual([r.text for r in [ReplayClient(self.path).chat("s", [])]], ["new"])

    def test_a_missing_recording_is_reported(self):
        with self.assertRaises(FileNotFoundError):
            ReplayClient(self.dir / "absent.jsonl")

    def test_an_agent_runs_the_same_from_a_recording_and_stops_when_it_runs_out(self):
        work = self.dir / "work"
        work.mkdir()
        (work / "a.txt").write_text("content")
        script = [reply("", ToolCall("c1", "read_file", {"path": "a.txt"})),
                  reply("", ToolCall("c2", "finish", {"summary": "read it"}))]
        box = Toolbox(work)
        live = run_agent(RecordingClient(ScriptedClient(script), self.path), "s", "go", box)
        again = run_agent(ReplayClient(self.path), "s", "go", Toolbox(work))
        self.assertEqual((live.finished, live.summary), (again.finished, again.summary))
        self.assertEqual(again.usage.cost_usd, 0.0)
        self.assertIn("content", again.messages[2]["content"])  # the tool really ran during the replay

        self.path.write_text(self.path.read_text().splitlines()[0] + "\n")  # cut the recording short
        short = run_agent(ReplayClient(self.path), "s", "go", Toolbox(work))
        self.assertEqual((short.finished, short.stop_reason), (False, "model_error"))


if __name__ == "__main__":
    unittest.main()
