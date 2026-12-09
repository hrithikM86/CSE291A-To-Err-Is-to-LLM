"""Offline provider, scheduling, real-adapter and payment integration checks."""
import asyncio
import copy
from contextlib import contextmanager
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace, ModuleType
import sys
import unittest
from unittest.mock import patch

import lineage
from endsem.common import (ROOT, MODES, EDITS, GenerationFailure, InfrastructureFailure, artifact, dependencies,
    extension_indices, folder, phases, read, save, roles)
from endsem.provider import Journal, cost


class Response:
    def __init__(self, content="def f(): return 1", finish="stop", model="test"):
        self.value = dict(id="fixture", model=model, choices=[dict(finish_reason=finish,
            message=dict(role="assistant", content=content))],
            usage=dict(prompt_tokens=10, completion_tokens=20, total_tokens=30,
                       completion_tokens_details=dict(reasoning_tokens=8)))
        self.choices = [SimpleNamespace(finish_reason=finish, message=SimpleNamespace(content=content))]

    def model_dump(self, **kwargs):
        return copy.deepcopy(self.value)


def decode(value):
    result = Response(value["choices"][0]["message"]["content"], value["choices"][0]["finish_reason"], value["model"])
    result.value = value
    return result


class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = dict(model="test", max_token=2048, temperature=0, base_url="http://local/v1")
        self.resource = SimpleNamespace(_client=SimpleNamespace(base_url="http://local/v1", max_retries=2))
        self.kwargs = dict(model="test", max_tokens=2048, temperature=0,
                           messages=[dict(role="user", content="original")])
        self.calls = 0
        token = lineage._current_role.set("coder")
        self.addCleanup(lineage._current_role.reset, token)

    async def transport(self, resource, **kwargs):
        self.calls += 1
        return Response()

    def journal(self, model="qwen", budget=1):
        value = Journal(self.root,budget)
        value.select(model,0,"injection",{"coder":self.config})
        return value

    def test_restart_reuses_response_without_network(self):
        asyncio.run(self.journal().invoke(self.transport,self.resource,(),self.kwargs))
        with patch("endsem.provider.decode",decode):
            asyncio.run(self.journal().invoke(self.transport,self.resource,(),self.kwargs))
        self.assertEqual(self.calls,1)
        self.assertEqual(self.resource._client.max_retries,0)

    def test_changed_request_rejected(self):
        asyncio.run(self.journal().invoke(self.transport,self.resource,(),self.kwargs))
        changed=dict(self.kwargs,messages=[dict(role="user",content="changed")])
        with self.assertRaises(InfrastructureFailure):
            asyncio.run(self.journal().invoke(self.transport,self.resource,(),changed))
        self.assertEqual(self.calls,1)

    def test_empty_response_is_saved_and_never_repeated(self):
        async def empty(resource,**kwargs):
            self.calls += 1
            return Response("", "length")
        with self.assertRaises(GenerationFailure):
            asyncio.run(self.journal().invoke(empty,self.resource,(),self.kwargs))
        with patch("endsem.provider.decode",decode), self.assertRaises(GenerationFailure):
            asyncio.run(self.journal().invoke(empty,self.resource,(),self.kwargs))
        self.assertEqual(self.calls,1)

    def test_uncertain_request_not_retried_automatically(self):
        async def fail(resource,**kwargs):
            self.calls += 1
            raise TimeoutError("fixture")
        with self.assertRaises(InfrastructureFailure):
            asyncio.run(self.journal().invoke(fail,self.resource,(),self.kwargs))
        with self.assertRaises(InfrastructureFailure):
            asyncio.run(self.journal().invoke(fail,self.resource,(),self.kwargs))
        self.assertEqual(self.calls,1)

    def test_nonempty_truncated_response_is_preserved(self):
        async def truncated(resource,**kwargs):
            return Response("def f(","length")
        response=asyncio.run(self.journal().invoke(truncated,self.resource,(),self.kwargs))
        self.assertEqual(response.choices[0].message.content,"def f(")

    def test_reasoning_not_billed_twice(self):
        self.assertAlmostEqual(cost({"response":Response().model_dump()}),(10*.25+20*.75)/1e6)

    def test_budget_stops_before_another_request(self):
        with self.assertRaises(InfrastructureFailure):
            asyncio.run(self.journal("deepseek",0).invoke(self.transport,self.resource,(),self.kwargs))
        self.assertEqual(self.calls,0)

    def test_transports_and_contexts_cannot_share_a_response(self):
        asyncio.run(self.journal().invoke(self.transport,self.resource,(),self.kwargs))
        other=self.journal()
        other.select("qwen",0,"drop",{"coder":self.config})
        asyncio.run(other.invoke(self.transport,self.resource,(),self.kwargs))
        self.assertEqual(self.calls,2)


class ScheduleTests(unittest.TestCase):
    def test_injected_result_takes_priority_over_its_baseline_reference(self):
        from endsem.report import final
        base={"checks":[{"status":"passed"}]}
        attacked={"checks":[{"status":"failed"}]}
        record={"result":{"evaluation":{"artifacts":{"baseline_final":base,"attacked_final":attacked}}}}
        self.assertEqual(final(record),attacked)

    def test_extension_sampling_is_fixed_and_contains_pilots(self):
        for count in (2,20,164):
            value=extension_indices(count)
            self.assertEqual(len(value),count)
            self.assertTrue({0,14} <= set(value))
            self.assertEqual(value,extension_indices(count))

    def test_all_dependencies_precede_their_consumer(self):
        plan={"extension_indices":list(range(164)),"repeats":3}
        ordered=phases(14,plan)
        self.assertEqual(sum(len(roles(p)) for p in ordered),52)
        for i,phase in enumerate(ordered):
            self.assertTrue(set(dependencies(phase)) <= set(ordered[:i]))


class AdapterTests(unittest.TestCase):
    @contextmanager
    def memory_runtime(self,rt):
        """Run the real memory algorithms against an in-memory MetaGPT interface."""
        from test_baseline import FakeAction,FakeProvider,FakeRole
        from uuid import uuid4
        class Message:
            def __init__(self,content,role="user",cause_by="UserRequirement",id=None):
                self.id=id or uuid4().hex
                self.content,self.role,self.cause_by=content,role,cause_by
        class Store:
            def __init__(self): self.messages=[]
            def get(self): return list(self.messages)
            def add(self,m): self.messages.append(m)
            def add_batch(self,m): self.messages.extend(m)
            def delete(self,m): self.messages.remove(m)
        class PersistentRole(FakeRole):
            def __init__(self,*args,**kwargs):
                super().__init__(*args,**kwargs)
                self.rc=SimpleNamespace(memory=Store())
            async def run(self,prompt):
                self.rc.memory.add(Message(prompt))
                output=await self.actions[0].run(self.rc.memory.get())
                response=Message(output,role=self.name,cause_by=type(self.actions[0]).__name__)
                self.rc.memory.add(response)
                return response
        def module(**attrs):
            value=ModuleType("fixture")
            value.__dict__.update(attrs)
            return value
        modules={"metagpt.actions":module(Action=FakeAction),
                 "metagpt.provider.openai_api":module(OpenAILLM=FakeProvider),
                 "metagpt.roles":module(Role=PersistentRole),"metagpt.schema":module(Message=Message),
                 "metagpt.utils.common":module(any_to_str=lambda x:type(x).__name__),
                 "metagpt_clean":module(ROLE_SPECS=rt["specs"])}
        old=rt["recording"]["role_classes"]
        rt["recording"]["role_classes"]=[FakeRole,PersistentRole]
        try:
            with patch.dict(sys.modules,modules), patch.object(FakeProvider,"acompletion_text",create=True):
                # patch.dict restores newly imported memory_recovery after this fixture.
                yield
        finally:
            rt["recording"]["role_classes"]=old

    def test_real_baseline_injection_recovery_and_a3_with_mocked_services(self):
        self.exercise("qwen")

    def test_hosted_adapter_with_all_recovery_modes_and_a3(self):
        self.exercise("deepseek")

    def exercise(self,model):
        # Exercise the actual project functions. Only transport and Docker are fake.
        from test_baseline import FakeProvider,FakeAction,FakeRole,FakeConfig,runtime
        from endsem import workflow
        from endsem.run_endsem import run_phase

        class Monitor:
            def __init__(self,*args):
                self.summary={"workflow_peak_rss":1,"docker_peak_bytes":None}
            def __enter__(self):
                return self
            def __exit__(self,*args):
                pass

        with tempfile.TemporaryDirectory(dir=ROOT / "runs",prefix="offline-endsem-") as directory:
            root=Path(directory)
            journal=Journal(root,1)
            rt=runtime()
            configs=workflow.pilot.baseline.load_configs(ROOT / "config/config2.yaml",rt)
            if model=="deepseek":
                for config in configs.values():
                    config.llm.model="api-deepseek-4.1-flash"
                    config.llm.base_url="https://tritonai-api.ucsd.edu/v1"
                    config.llm.max_token=8192
            config_plan={r:workflow.pilot.baseline.settings(c) for r,c in configs.items()}
            plan={"image_id":"fixture-image","settings":{model:config_plan},"tracer_trials":1}
            plan.update(indices=[14],pilot_indices=[14],extension_indices=[14],repeats=3)

            async def transport(resource,**kwargs):
                return Response("from typing import List\ndef all_prefixes(string: str) -> List[str]:\n"
                                "    return [string[:i] for i in range(1,len(string)+1)]\n",model=kwargs["model"])

            async def ask(provider,prompt,system_msgs=None,format_msgs=None):
                provider.model=provider.config.model
                messages=[dict(role="system",content=s) for s in system_msgs]+list(format_msgs or [])+[dict(role="user",content=prompt)]
                kwargs=dict(model=provider.config.model,max_tokens=provider.config.max_token,
                    temperature=provider.config.temperature,messages=messages)
                if "memory_recovery" in sys.modules:
                    sys.modules["memory_recovery"].REQUESTS.append(copy.deepcopy(messages))
                resource=SimpleNamespace(_client=SimpleNamespace(base_url=provider.config.base_url,max_retries=0))
                response=await journal.invoke(transport,resource,(),kwargs)
                provider.prompt += 10
                provider.completion += 20
                return response.choices[0].message.content

            async def call_role(config,stage,guidance,payload):
                action=FakeAction(guidance,config)
                role=FakeRole(stage,stage,"goal",[action],config)
                response=await role.run(json.dumps(payload))
                workflow.pilot.recovery.call_role.last=dict(model=config.llm.model,elapsed_seconds=.1,
                                                            prompt_tokens=10,completion_tokens=20)
                return response.content

            def grade(code,item,suite,image):
                checks=[dict(kind="official",name="official_humaneval",status="passed")]
                checks += [dict(kind="additional",name=c["name"],status="passed") for c in suite["cases"]]
                return dict(official_status="passed",additional_total=len(suite["cases"]),
                            additional_counts=dict(passed=len(suite["cases"]),failed=0,timeout=0,unresolved=0),checks=checks)

            with self.memory_runtime(rt), patch.object(FakeProvider,"aask",ask), \
                 patch.object(workflow.pilot.recovery,"call_role",side_effect=call_role), \
                 patch("endsem.measure.Memory",Monitor), \
                 patch("check_suites.evaluate_artifact",side_effect=grade), \
                 patch("a3_validate_fresh.evaluate_artifact",side_effect=grade), \
                 patch("a3_validate_fresh.subprocess.run"), \
                 patch("a3_validate_fresh.subprocess.check_output",return_value="fixture-image"), \
                 patch("endsem.provider.decode",decode):
                selected = ["baseline","injection",*MODES,*["harmless-"+e for e in EDITS],
                            *["a3-"+m for m in MODES],"memory-faulty",*["memory-"+m for m in MODES],"full-restart",
                            *[f"determinism-{role}-{r}" for role in ("coder","test_engineer") for r in range(3)]]
                for phase in selected:
                    record=run_phase(root,model,14,phase,plan,configs,rt,journal)
                    self.assertEqual(record["status"],"completed")
                payment=read(folder(root,model,14,"a3-drop") / "phase.json")["result"]["payments"]
                self.assertEqual(payment["approve"]["additional_payments"],1)
                self.assertEqual(payment["deny"]["additional_payments"],0)
                before=len(journal.entries())
                run_phase(root,model,14,"drop",plan,configs,rt,journal)
                self.assertEqual(len(journal.entries()),before)
                import benchmark_tracer_memory as tracer
                for control in tracer.MODES:
                    measured=tracer.worker(SimpleNamespace(worker=control,task=14,decision="approve",
                        source=folder(root,model,14,"injection"),recovery=folder(root,model,14,"drop")))
                    self.assertGreater(measured["peak_bytes"],0)
                    if control=="tracer_with_a3":
                        self.assertEqual(measured["a3_status"],"repayment_completed")
                self.assertEqual(len(journal.entries()),before)
                from endsem.report import build
                report = build(root,plan,journal)
                self.assertEqual(next(r for r in report["correctness"]
                    if r["model"]==model and r["phase"]=="drop" and r["output"]=="final")["all_pass"],1)
                self.assertTrue((root / "report.html").exists())
                self.assertTrue((root / "per_agent_usage.csv").exists())


if __name__ == "__main__":
    unittest.main()
