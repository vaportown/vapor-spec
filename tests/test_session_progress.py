"""Portable examples for observed action-time in one admitted clock epoch."""
import json
from pathlib import Path
import unittest

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "session-progress"
TABLE = json.loads((FIXTURES / "states.json").read_text())
TRACES = json.loads((FIXTURES / "traces.json").read_text())
BINDING = ("host-A", "log-A", "boot-A", "session-A", "writer-A", "action-A", "attempt-1", "policy-1")
MEASURES = ("timely", "overdue", "person", "external", "unknown")


def number(value):
    if type(value) is not int or not 0 <= value <= (1 << 53) - 1:
        raise ValueError("invalid fixture clock or allowance")
    return value


EVENT_ARITY = {"admit": 1, "resume": 0, "retire": 0, "wait_person": 0, "wait_external": 1,
              "gap": 0, "watermark": 0, "other_signal": 0, "result": 1, "epoch_end": 0,
              "snapshot_runnable": 1, "snapshot_person": 1, "snapshot_external": 1}


def decode(row):
    if type(row) is not list:
        raise ValueError("expected an event array")
    at, event, *args = row
    if EVENT_ARITY.get(event) != len(args):
        raise ValueError("unsupported event or arguments")
    if event == "epoch_end":
        if at is not None:
            raise ValueError("an epoch break has no comparable time")
    else:
        number(at)
    if event in {"admit", "wait_external", "snapshot_runnable", "snapshot_person"}:
        number(args[0])
    if event == "snapshot_external":
        if type(args[0]) is not list or len(args[0]) != 2:
            raise ValueError("expected deadline and allowance")
        args[0] = tuple(number(value) for value in args[0])
    if event == "result" and args[0] not in {*TABLE["witness"].values(), "input_written"}:
        raise ValueError("unsupported result")
    return (at, event, *args)


class Episode:
    """Fold a finite stream that a host observer already authenticated and scoped."""

    def __init__(self, kind):
        self.witness = TABLE["witness"][kind]
        self.binding = BINDING + (kind,)
        self.invalid = False
        self.state = "unobserved"
        self.at = None
        self.last_observation = None
        self.allowance = None
        self.external_due = None
        self.time = dict.fromkeys(MEASURES, 0)
        self.seen = {}

    def advance(self, at, gap=False):
        if self.at is None:
            self.at = at
            return
        delta = at - self.at
        if delta < 0:
            raise ValueError("clock discontinuity")
        before, self.at = self.at, at
        if gap or self.state == "unknown":
            self.time["unknown"] += delta
        elif self.state == "runnable":
            timely = min(delta, self.allowance)
            self.time["timely"] += timely
            self.time["overdue"] += delta - timely
            self.allowance -= timely
        elif self.state == "external":
            covered = min(delta, max(0, self.external_due - before))
            self.time["external"] += covered
            self.time["unknown"] += delta - covered
            if at > self.external_due:
                self.state = TABLE["transitions"][self.state]["deadline_elapsed"]
        elif self.state == "person":
            self.time["person"] += delta

    def receive(self, seq, row, binding=None, authoritative=True):
        if self.invalid:
            raise ValueError("discard this invalid stream")
        try:
            self.apply(seq, row, self.binding if binding is None else binding, authoritative)
        except (TypeError, IndexError, ValueError) as error:
            self.invalid = True
            raise ValueError("invalid observation stream") from error

    def apply(self, seq, row, binding, authoritative):
        # Binding comes from the collector. A body cannot assert or switch it.
        if binding != self.binding or not authoritative:
            return
        number(seq)
        canonical = decode(row)
        if seq in self.seen:
            if self.seen[seq] != canonical:
                raise ValueError("conflicting replay")
            return
        if seq != len(self.seen) + 1:
            raise ValueError("unresolved sequence gap")
        self.seen[seq] = canonical
        at, event, *args = canonical
        if self.state in {"completed", "retired", "epoch_ended"}:
            return
        if event == "epoch_end":
            self.state = TABLE["transitions"][self.state]["epoch_end"]
            return
        if self.last_observation is not None and at < self.last_observation:
            raise ValueError("clock discontinuity")
        self.last_observation = at
        if event == "other_signal" or (event == "result" and args != [self.witness]):
            return
        if self.state == "unobserved" and event != "admit":
            return
        self.advance(at, gap=event == "gap")
        if event == "watermark":
            return
        if event == "gap" and self.state == "unknown":
            return
        if event not in TABLE["transitions"][self.state]:
            raise ValueError("missing applicable transition")
        self.state = TABLE["transitions"][self.state][event]
        if event == "admit":
            self.allowance = args[0]
        elif event.startswith("snapshot_"):
            restored = args[0][1] if event == "snapshot_external" else args[0]
            if restored > self.allowance:
                raise ValueError("a snapshot cannot extend the same action allowance")
            self.allowance = restored
        if event in {"wait_external", "snapshot_external"}:
            deadline = args[0][0] if event == "snapshot_external" else args[0]
            if deadline < at:
                raise ValueError("expired external wait")
            self.external_due = deadline

    def overdue_share(self):
        if self.invalid:
            raise ValueError("no figure for an invalid stream")
        eligible = self.time["timely"] + self.time["overdue"]
        return self.time["overdue"] / eligible if eligible else None


class SessionProgressTests(unittest.TestCase):
    def test_interchange_cases(self):
        for case in TRACES:
            with self.subTest(case=case["name"]):
                episode = Episode(case["class"])
                for seq, row in enumerate(case["events"], 1):
                    episode.receive(seq, row)
                self.assertEqual([episode.state, list(episode.time.values())], case["expect"])
                eligible = episode.time["timely"] + episode.time["overdue"]
                self.assertEqual(episode.overdue_share(), episode.time["overdue"] / eligible if eligible else None)

    def test_replay_foreign_evidence_and_lost_history(self):
        episode = Episode("folder_choice")
        for i in range(len(episode.binding)):
            changed = list(episode.binding)
            changed[i] += "-other"
            episode.receive(1, [50, "admit", 9], binding=tuple(changed))
        episode.receive(1, [50, "admit", 9], authoritative=False)
        self.assertIsNone(episode.at)
        for seq, row in [(1,[5,"admit",2]), (2,[8,"watermark"]), (3,[10,"gap"]), (4,[19,"snapshot_runnable",0])]:
            episode.receive(seq,row)
            episode.receive(seq,row)
        self.assertEqual(list(episode.time.values()), [2,1,0,0,11])
        with self.assertRaises(ValueError):
            episode.receive(2, [9,"watermark"])
        with self.assertRaises(ValueError):
            episode.overdue_share()
        with self.assertRaises(ValueError):
            Episode("folder_choice").receive(7, [21,"result","client_advanced"])

    def test_new_clock_stops_exposure_without_cross_epoch_subtraction(self):
        episode = Episode("tool_call")
        for seq, row in enumerate([[2,"admit",3],[7,"watermark"],[None,"epoch_end"],[99999,"watermark"]],1):
            episode.receive(seq,row)
        self.assertEqual(episode.state, "epoch_ended")
        self.assertEqual(list(episode.time.values()), [3,2,0,0,0])
        self.assertNotEqual(episode.state, "completed")

    def test_splitting_covered_time_preserves_all_durations(self):
        for case in TRACES:
            events = case["events"]
            # A gap and a foreign signal establish no coverage over the previous interval.
            for index in range(1,len(events)):
                previous, current = events[index - 1], events[index]
                if current[1] in {"gap", "other_signal"} or previous[1] in {"other_signal", "result", "retire"}:
                    continue
                if current[1] == "result" and current[2] != TABLE["witness"][case["class"]]:
                    continue
                midpoint = previous[0] + (current[0] - previous[0]) // 2
                expanded = events[:index] + [[midpoint,"watermark"]] + events[index:]
                episode = Episode(case["class"])
                for seq,row in enumerate(expanded,1):
                    episode.receive(seq,row)
                self.assertEqual([episode.state,list(episode.time.values())],case["expect"],case["name"])

    def test_clock_reversal_and_forged_deadline_have_no_figure(self):
        for row in ([1,"watermark"], [3,"deadline_elapsed"]):
            episode = Episode("tool_call")
            episode.receive(1,[2,"admit",5])
            episode.receive(2,[3,"wait_external",9])
            with self.assertRaises(ValueError):
                episode.receive(3,row)
            with self.assertRaises(ValueError):
                episode.overdue_share()

    def test_a_gap_cannot_restore_more_runnable_time_than_remained(self):
        for snapshot,arg in [("snapshot_runnable",1000),("snapshot_external",[20,1000]),("snapshot_person",1000)]:
            episode = Episode("tool_call")
            rows = [[0,"admit",5],[4,"watermark"],[8,"gap"],[10,snapshot,arg]]
            with self.assertRaises(ValueError):
                for seq,row in enumerate(rows,1):
                    episode.receive(seq,row)
            with self.assertRaises(ValueError):
                episode.overdue_share()

    def test_unknown_signal_shape_and_nonmonotonic_irrelevant_observation(self):
        for rows in [[[0,"admit",5],[60,"other_signal"],[2,"result","tool_returned"]],
                     [[0,"admit",5],[10,"watermark","unsupported"]],
                     [[0,"admit",5],[10,"result","future_result",True]],
                     [[0,"admit",5],[10,"future_signal"]]]:
            episode = Episode("tool_call")
            with self.assertRaises(ValueError):
                for seq,row in enumerate(rows,1):
                    episode.receive(seq,row)

    def test_replayed_input_is_validated_and_detached_from_caller(self):
        episode = Episode("tool_call")
        initial = [0,"admit",5]
        episode.receive(1,initial)
        initial[2] = 700
        episode.receive(1,[0,"admit",5])
        with self.assertRaises(ValueError):
            episode.receive(1,initial)
        for changed in ([False,"admit",5.0], [0,"admit",True]):
            episode = Episode("tool_call")
            episode.receive(1,[0,"admit",5])
            with self.assertRaises(ValueError):
                episode.receive(1,changed)
        episode = Episode("tool_call")
        episode.receive(1,[0,"admit",5])
        episode.receive(2,[1,"gap"])
        restored = [2,"snapshot_external",[8,4]]
        episode.receive(3,restored)
        restored[2][1] = 999
        episode.receive(3,[2,"snapshot_external",[8,4]])
        with self.assertRaises(ValueError):
            episode.receive(3,restored)

    def test_table_has_reachable_states_and_terminal_outcomes_have_no_actions(self):
        transitions = TABLE["transitions"]
        reached = {"unobserved"}
        for _ in transitions:
            reached |= {end for state in reached for end in transitions[state].values()}
        self.assertEqual(reached, set(transitions))
        self.assertEqual(transitions["completed"], {})
        self.assertEqual(transitions["retired"], {})
        self.assertEqual(transitions["epoch_ended"], {})
