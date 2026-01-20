#!/usr/bin/env python3
import hashlib, time, os
from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum

class ModelTier(Enum):
    SIMPLE="simple"
    STANDARD="standard"
    COMPLEX="complex"
    EXPERT="expert"

class ModelConfig:
    def __init__(self, name, provider, tier, cost_per_1k_tokens, max_tokens=4096):
        self.name=name
        self.provider=provider
        self.tier=tier
        self.cost_per_1k_tokens=cost_per_1k_tokens
        self.max_tokens=max_tokens
        self.available=self._check_availability()

    def _check_availability(self):
        api_key_map={"anthropic":"ANTHROPIC_API_KEY","openai":"OPENAI_API_KEY","google":"GOOGLE_API_KEY","xai":"XAI_API_KEY"}
        env=api_key_map.get(self.provider)
        if not env:
            return True
        return bool(os.getenv(env))

    def estimate_cost(self, tokens):
        return (tokens/1000)*self.cost_per_1k_tokens

class ModelRouter:
    def __init__(self):
        self.models=self._init_models()
        self.routing_log=[]

    def _init_models(self):
        return {
            ModelTier.SIMPLE: [
                ModelConfig("gemini-1.5-flash","google",ModelTier.SIMPLE,0.00015),
                ModelConfig("gpt-3.5-turbo","openai",ModelTier.SIMPLE,0.0005),
                ModelConfig("llama3.2","ollama",ModelTier.SIMPLE,0.0),
            ],
            ModelTier.STANDARD: [
                ModelConfig("gpt-4o-mini","openai",ModelTier.STANDARD,0.00015),
                ModelConfig("claude-3-5-haiku","anthropic",ModelTier.STANDARD,0.0008),
            ],
            ModelTier.COMPLEX: [
                ModelConfig("claude-3-5-sonnet","anthropic",ModelTier.COMPLEX,0.003),
                ModelConfig("grok-2","xai",ModelTier.COMPLEX,0.005),
                ModelConfig("gpt-4","openai",ModelTier.COMPLEX,0.03),
            ],
            ModelTier.EXPERT: [
                ModelConfig("gpt-4o","openai",ModelTier.EXPERT,0.01),
                ModelConfig("claude-3-opus","anthropic",ModelTier.EXPERT,0.015),
            ]
        }

    def _infer_tier(self, task_type):
        if task_type in ["simple_vote","binary_classification"]:
            return ModelTier.SIMPLE
        if task_type in ["market_synthesis","regulatory_review"]:
            return ModelTier.EXPERT
        if task_type in ["multi_factor_analysis","debate_response"]:
            return ModelTier.COMPLEX
        return ModelTier.STANDARD

    def route(self, task_type, complexity="auto", prefer_provider=None):
        tier = self._infer_tier(task_type) if complexity=="auto" else ModelTier(complexity)
        avail = [m for m in self.models[tier] if m.available]
        if not avail:
            tier_order=[ModelTier.EXPERT,ModelTier.COMPLEX,ModelTier.STANDARD,ModelTier.SIMPLE]
            idx=tier_order.index(tier)
            for t in tier_order[idx+1:]:
                avail=[m for m in self.models[t] if m.available]
                if avail:
                    tier=t
                    break
        if not avail:
            raise RuntimeError("No models available")

        if prefer_provider:
            pm=[m for m in avail if m.provider==prefer_provider]
            sel=pm[0] if pm else avail[0]
        else:
            sel=min(avail, key=lambda m:m.cost_per_1k_tokens)

        self.routing_log.append({"task_type":task_type,"tier":tier.value,"selected_model":sel.name,"provider":sel.provider,"timestamp": datetime.utcnow().isoformat()+"Z"})
        return sel

class CostOptimizer:
    def __init__(self, budget_usd=1000.0):
        self.budget_usd=budget_usd
        self.spent_usd=0.0
        self.cost_log=[]
    def track_cost(self, model, tokens_used):
        cost=model.estimate_cost(tokens_used)
        self.spent_usd += cost
        self.cost_log.append({"model": model.name, "provider": model.provider, "tokens": tokens_used, "cost_usd": cost, "timestamp": datetime.utcnow().isoformat()+"Z"})
        return cost
    def is_budget_exceeded(self):
        return self.spent_usd >= self.budget_usd
    def get_cost_breakdown(self):
        by_provider={}
        for e in self.cost_log:
            by_provider[e["provider"]] = by_provider.get(e["provider"],0.0) + e["cost_usd"]
        return {"total_spent": round(self.spent_usd,4), "budget": self.budget_usd, "remaining": round(self.budget_usd-self.spent_usd,4), "by_provider": {k: round(v,4) for k,v in by_provider.items()}}

class ResponseCache:
    def __init__(self, max_size=1000):
        self.cache={}
        self.max_size=max_size
        self.hits=0; self.misses=0
    def _key(self, prompt, model):
        return hashlib.sha256(f"{model}:{prompt}".encode()).hexdigest()
    def get(self, prompt, model):
        k=self._key(prompt,model)
        if k in self.cache:
            self.hits += 1
            return self.cache[k]["response"]
        self.misses += 1
        return None
    def set(self, prompt, model, response):
        k=self._key(prompt,model)
        if len(self.cache) >= self.max_size:
            oldest = min(self.cache.keys(), key=lambda x:self.cache[x]["ts"])
            del self.cache[oldest]
        self.cache[k]={"response": response, "ts": time.time()}
    def stats(self):
        total=self.hits+self.misses
        return {"size": len(self.cache), "hit_rate": (self.hits/total if total else 0.0)}

class IntentEngine:
    def __init__(self, budget_usd=1000.0, enable_cache=True):
        self.router=ModelRouter()
        self.optimizer=CostOptimizer(budget_usd)
        self.cache=ResponseCache() if enable_cache else None

    def execute(self, task_type, prompt, complexity="auto", prefer_provider=None):
        route_model = self.router.route(task_type, complexity, prefer_provider)

        if self.cache:
            cached = self.cache.get(prompt, route_model.name)
            if cached:
                return {"response": cached, "model_used": route_model.name, "provider": route_model.provider, "cost_usd": 0.0, "cached": True}

        model = route_model
        if self.optimizer.is_budget_exceeded():
            # forced cheapest
            all_models=[m for t in self.router.models.values() for m in t if m.available]
            model=min(all_models, key=lambda m:m.cost_per_1k_tokens)

        response = f"[Simulated {model.name} response: {prompt[:60]}...]"
        cost = self.optimizer.track_cost(model, 500)

        if self.cache:
            self.cache.set(prompt, model.name, response)

        return {"response": response, "model_used": model.name, "provider": model.provider, "cost_usd": cost, "cached": False}

    def stats(self):
        return {"costs": self.optimizer.get_cost_breakdown(), "cache": self.cache.stats() if self.cache else {}}

def demo_intent_engine():
    print("🧠 Intent Engine Demo")
    e=IntentEngine(budget_usd=1.0, enable_cache=True)
    r1=e.execute("simple_vote","Generate adoption for UPI")
    print(r1)
    r2=e.execute("multi_factor_analysis","Analyze premium launch")
    print(r2)
    r3=e.execute("simple_vote","Generate adoption for UPI")
    print(r3)
    print(e.stats())

if __name__=="__main__":
    demo_intent_engine()
