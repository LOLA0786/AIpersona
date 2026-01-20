#!/usr/bin/env python3
import hashlib, time
from datetime import datetime
from typing import Dict, List, Optional, Callable
from enum import Enum

class ActionStatus(Enum):
    PENDING="pending"
    APPROVED="approved"
    REJECTED="rejected"

class PolicyResult(Enum):
    ALLOW="allow"
    DENY="deny"
    REQUIRE_APPROVAL="require_approval"

class Policy:
    def __init__(self, name: str, rule_fn: Callable, priority: int=0):
        self.name=name
        self.rule_fn=rule_fn
        self.priority=priority
    def evaluate(self, action: Dict)->PolicyResult:
        return self.rule_fn(action)

class PolicyEngine:
    def __init__(self):
        self.policies=[]
        self.evaluation_log=[]
    def add_policy(self, policy: Policy):
        self.policies.append(policy)
        self.policies.sort(key=lambda p:p.priority, reverse=True)
    def evaluate_action(self, action: Dict)->PolicyResult:
        for p in self.policies:
            res = p.evaluate(action)
            if res == PolicyResult.DENY:
                return PolicyResult.DENY
        if any(p.evaluate(action)==PolicyResult.REQUIRE_APPROVAL for p in self.policies):
            return PolicyResult.REQUIRE_APPROVAL
        return PolicyResult.ALLOW

class AnomalyDetector:
    def __init__(self):
        self.vote_history=[]
    def record_vote(self, persona_id: str, vote: Dict):
        self.vote_history.append({"persona_id": persona_id, "vote": vote, "timestamp": datetime.utcnow().isoformat()+"Z"})
    def detect_anomalies(self, persona_id: str, vote: Dict)->List[str]:
        pv = [v for v in self.vote_history if v["persona_id"]==persona_id]
        if len(pv) < 3:
            return []
        hist = [v["vote"].get("adoption_prob",0) for v in pv]
        avg = sum(hist)/len(hist)
        cur = vote.get("adoption_prob",0)
        dev = abs(cur-avg)
        out=[]
        if dev > 0.5:
            out.append(f"Extreme deviation from history ({dev:.2%})")
        return out

class ApprovalWorkflow:
    def __init__(self):
        self.pending={}
    def request_approval(self, action: Dict, stakeholders: List[Dict])->str:
        aid = hashlib.sha256(f"{action.get('type')}_{time.time()}".encode()).hexdigest()[:12]
        self.pending[aid]={"action":action,"stakeholders":stakeholders,"approvals":{}, "status":"pending"}
        return aid

class UAALAuthorizer:
    def __init__(self, vault_id: str):
        self.vault_id=vault_id
        self.policy_engine=PolicyEngine()
        self.anomaly_detector=AnomalyDetector()
        self.approval_workflow=ApprovalWorkflow()
        self.action_history=[]
        self._init_default_policies()

    def _init_default_policies(self):
        def block_extreme_confidence(action: Dict)->PolicyResult:
            if action.get("type")=="persona_vote":
                conf = action.get("vote",{}).get("confidence",0)
                if conf>0.98 or conf<0.02:
                    return PolicyResult.DENY
            return PolicyResult.ALLOW

        def rate_limit(action: Dict)->PolicyResult:
            if action.get("type")=="persona_vote":
                pid = action.get("persona_id")
                recent = [a for a in self.action_history[-50:] if a.get("persona_id")==pid]
                if len(recent)>10:
                    return PolicyResult.DENY
            return PolicyResult.ALLOW

        self.policy_engine.add_policy(Policy("block_extreme_confidence", block_extreme_confidence, 10))
        self.policy_engine.add_policy(Policy("rate_limit_voting", rate_limit, 8))

    def authorize_action(self, action: Dict)->Dict:
        anomalies=[]
        if action.get("type")=="persona_vote":
            anomalies = self.anomaly_detector.detect_anomalies(action.get("persona_id"), action.get("vote",{}))

        pr = self.policy_engine.evaluate_action(action)
        result={"authorized":False,"status":ActionStatus.PENDING.value,"reason":"","anomalies":anomalies,"timestamp": datetime.utcnow().isoformat()+"Z"}

        if pr==PolicyResult.DENY:
            result["status"]=ActionStatus.REJECTED.value
            result["reason"]="Blocked by policy"
        elif pr==PolicyResult.ALLOW:
            result["authorized"]=True
            result["status"]=ActionStatus.APPROVED.value
            result["reason"]="Authorized"
        else:
            result["reason"]="Requires approval"

        self.action_history.append({**action,"uaal_result":result})
        if action.get("type")=="persona_vote":
            self.anomaly_detector.record_vote(action.get("persona_id"), action.get("vote",{}))
        return result

def demo_uaal():
    print("🛡️ UAAL Demo")
    u = UAALAuthorizer("client_demo")
    action = {"type":"persona_vote","persona_id":"IN-PER-000001","vote":{"adoption_prob":0.6,"confidence":0.7}}
    print(u.authorize_action(action))
    bad = {"type":"persona_vote","persona_id":"IN-PER-000002","vote":{"adoption_prob":0.6,"confidence":0.99}}
    print(u.authorize_action(bad))

if __name__=="__main__":
    demo_uaal()
