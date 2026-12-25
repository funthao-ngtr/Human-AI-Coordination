import unittest
from copy import deepcopy
from collections import Counter
from .button_pair import detect, metadata, Handoff, VARIANT
from .env import Trial, routes, bank


class ButtonTests(unittest.TestCase):
    def test_colors_order_and_targets(self):
        for level, color in [(5,"yellow"), (6,"green"), (7,"green")]:
            e = Trial(level, "baseline")
            e.reset(seed=0)
            s = deepcopy(e.state)
            layout = deepcopy(metadata(level))
            s["doors"].reverse()
            s["buttons"].reverse()
            pair, = detect(layout, s)
            self.assertEqual((pair.front, pair.rear, pair.color), (1, 0, color))
            self.assertEqual(pair.door, len(s["doors"])-1)
            plate = layout["buttons"][0]
            plate["color"] = "pink"
            self.assertFalse(detect(layout, s))
            plate["color"] = color
            s["buttons"][0]["rect"][1] -= 100
            self.assertFalse(detect(layout, s))
            s["buttons"][0]["rect"][1] += 100
            s["buttons"][0]["targets"] = []
            self.assertFalse(detect(layout, s))
            e.close()

    def test_script_and_eval(self):
        for level in (6,7):
            for train in (True, False):
                e = Trial(level, VARIANT, train)
                ob,_ = e.reset(seed=0)
                self.assertEqual(len(ob["fire"]), 664)
                self.assertEqual(ob["water"][248], 1)
                self.assertEqual(ob["fire"][249], 0)
                totals = Counter()
                for a in routes.actions(level):
                    ob,_,_,_,info = e.step(a)
                    totals.update(info["reward_components"])
                self.assertTrue(e.state["success"])
                phases = ["pair_ready","front_held","front_wait","front_pass",
                          "rear_held","takeover","rear_pass","supported_relay"]
                ticks = [e.events[k] for k in phases]
                self.assertEqual(ticks, sorted(ticks))
                self.assertEqual(ob["water"][263], 1)
                self.assertEqual(totals["extra_supported_relay"], float(train))
                if not train:
                    self.assertFalse(any(k.startswith("extra_") for k in totals))
                e.close()

    def test_reverse_start(self):
        for level, prefix in [(6,848),(7,842)]:
            e = Trial(level, VARIANT)
            e.prefix = prefix
            ob,_ = e.reset(seed=0)
            self.assertTrue(e.handoff.ready)
            self.assertTrue(e.first)
            self.assertEqual(ob[e.first][260], 1)
            for action in list(routes.actions(level))[prefix//2:]:
                e.step(action)
            self.assertTrue(e.state["success"])
            self.assertIn("supported_relay", e.events)
            self.assertNotIn("front_pass", e.finished[-1])
            e.close()

    def test_roles(self):
        e = Trial(7, VARIANT)
        for a,b in (("fire","water"),("water","fire")):
            e.reset(seed=0)
            s = deepcopy(e.state)
            for who,x in [(a,830),(b,650)]:
                s["players"][who].update(rect=[x,623,30,42],on_ground=True)
            s["buttons"][0]["active"] = True
            e.parts = {}
            e.enabled = True
            e.handoff.tick(e,s,s)
            self.assertEqual(e.handoff.keeper,a)
            self.assertLess(e.handoff.target(e,s,a),1000)
            self.assertGreater(e.handoff.target(e,s,b),1000)
            e.first = b
            self.assertLess(e.handoff.target(e,s,a),1000)
            s["players"][b]["rect"][0]=1190
            s["buttons"][1]["active"]=True
            self.assertGreater(e.handoff.target(e,s,a),1000)
        e.close()
