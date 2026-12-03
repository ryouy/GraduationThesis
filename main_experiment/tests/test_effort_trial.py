import unittest,json
from main_experiment.common.effort_trial import assess,compare

class EffortTrialTests(unittest.TestCase):
    def test_generation_guard(self):
        r={"id":"g","kind":"generation","body":{"input":"Create exactly 1 descriptions. Forbidden lexical forms: ['dog']. Return JSON"}}
        self.assertFalse(assess(r,json.dumps({"sentences":["The dog rests beside a warm wooden door."]}))[0]["machine_pass"])
        with self.assertRaises(ValueError):assess(r,'{"sentences":[]}')
    def test_comparison_does_not_adopt(self):
        r={"id":"d","kind":"duplicate","body":{"input":'No extra prose. [{"id":"e","a":"First.","b":"Second."}]'}}
        def arm(v):return {"d":{"text":json.dumps({"decisions":[{"id":"e","verdict":v,"reason":"test"}]}),"output_tokens":100}}
        out=compare([r],{"medium":arm("duplicate"),"low":arm("distinct")})
        self.assertEqual(out["rows"][0]["unsafe_relaxations"],1)
        self.assertFalse(out["adopted"])
        self.assertNotIn("medium",out["human_review"][0])

    def test_multiline_quality_prompt(self):
        r={"id":"q","kind":"quality","body":{"input":'No extra prose. X={\n "name":"dog"\n}\n Y={\n "name":"tree"\n}\n\n[{"id":"a","sentence":"A sentence","style":"structure","label":"X"}]'}}
        a={"id":"a","naturalness":5,"reason":"test",**{k:"pass" for k in ("facts","form","style","discriminative","exposure")}}
        self.assertEqual(assess(r,json.dumps({"audits":[a]}))[0]["decision"],"pass")
