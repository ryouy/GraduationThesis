"""文章生成・監査用OpenAI APIの共通入口。出力の永続化はCheckpoint側で行う。"""
import time

class BudgetExceeded(RuntimeError):
    pass

class TextAPI:
    def __init__(self, client, *, model, reasoning_effort="medium", max_retries=5,
                 token_budget=None, input_price_per_million=None, output_price_per_million=None,
                 usd_budget=None, initial_usage=None):
        self.client,self.model,self.effort=client,model,reasoning_effort
        self.max_retries=min(5,max_retries)
        self.token_budget,self.usd_budget=token_budget,usd_budget
        self.prices=(input_price_per_million,output_price_per_million)
        self.usage=dict(initial_usage or {"input_tokens":0,"output_tokens":0,"calls":0})
        if usd_budget is not None and any(x is None or x<0 for x in self.prices):
            raise ValueError("費用上限には確認済み単価が必要")

    @property
    def estimated_usd(self):
        if any(x is None for x in self.prices):
            return None
        return (self.usage["input_tokens"]*self.prices[0]+self.usage["output_tokens"]*self.prices[1])/1e6

    def generate(self,prompt,*,max_output_tokens,input_token_upper_bound):
        if not isinstance(input_token_upper_bound,int) or input_token_upper_bound<=0 or max_output_tokens<=0:
            raise ValueError("予算計算用の保守的な入力上限と出力上限が必要")
        if self.token_budget is not None and sum(self.usage[k] for k in ("input_tokens","output_tokens"))+input_token_upper_bound+max_output_tokens>self.token_budget:
            raise BudgetExceeded("token予算不足")
        if self.usd_budget is not None and self.estimated_usd+(input_token_upper_bound*self.prices[0]+max_output_tokens*self.prices[1])/1e6>self.usd_budget:
            raise BudgetExceeded("費用上限に到達")
        # SDK内部再試行を無効にし、応答喪失など課金不明の状態は停止する。
        client=self.client.with_options(max_retries=0)
        for attempt in range(self.max_retries+1):
            self.usage["calls"]+=1
            try:
                response=client.responses.create(model=self.model,input=prompt,
                    reasoning={"effort":self.effort},max_output_tokens=max_output_tokens)
                break
            except Exception as exc:
                status=getattr(exc,"status_code",None)
                if status!=429 or attempt==self.max_retries:
                    raise RuntimeError(f"文章API停止: status={status}。課金・保存状況を確認") from None
                retry=getattr(getattr(exc,"response",None),"headers",{}).get("Retry-After")
                time.sleep(max(2**attempt,float(retry or 0)))
        if response.usage is None:
            raise RuntimeError("usage不明。予算を確認してから再開")
        self.usage["input_tokens"]+=response.usage.input_tokens
        self.usage["output_tokens"]+=response.usage.output_tokens
        return {"text":response.output_text,"response_id":response.id,"usage":dict(self.usage),
                "estimated_usd":self.estimated_usd}

