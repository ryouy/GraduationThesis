# M017 再発防止設計案

## 2026-12-11 JST — M017 包括的な再発防止設計（MASTER承認前・実装対象外）

### 1. 対応状況と根拠
2026-12-11確認。公式 [GPT-6 Luna](https://developers.openai.com/api/docs/models/gpt-6-luna) はStructured Outputs対応を掲載。[Responses API](https://developers.openai.com/api/reference/resources/responses/methods/create) の `text.format` に `type:json_schema,name,schema,strict:true` を指定する。[Background guide](https://developers.openai.com/api/docs/guides/background?site_locale=en) はLunaの2h/8h割引窓をpublic betaと記載（Standard、background=true、stream=falseまたは省略）。各機能の文書上の対応は確認したが、Luna + medium + 2h + strict schemaの組合せ・現在のSDK/アカウントでの実動作は未検証。実API試験は別途承認が必要。拒否・incomplete・通信障害・意味的誤りはschemaで解消しない。[Structured Outputs guide](https://developers.openai.com/api/docs/guides/structured-outputs?api-mode=responses) のsubsetのみ使用する。

### 2. JSON Schema案（01/02、生成・監査の全5種類）
以下は仕様記述用Python疑似コード。現行のdata.json、ID、生成順、合否基準を維持し、実装・有効化は別PRで承認後に行う。

```python
def obj(fields):
    return {"type":"object","properties":fields,
            "required":list(fields),"additionalProperties":False}
def array(items,n=None):
    return {"type":"array","items":items,
            **({"minItems":n,"maxItems":n} if n is not None else {})}
def enum(values):
    return {"type":"string","enum":list(values)}
S={"type":"string"}
Q=enum(["pass","fail","uncertain"])
D=enum(["distinct","duplicate","uncertain"])
def candidates_schema(n):
    return obj({"candidates":array(obj({
        **{k:S for k in ("name","definition","pos","ambiguity",
                          "concreteness","familiarity","clarity")},
        "aliases":array(S)}),n)})
def concept_audit_schema(ids):
    return obj({"audits":array(obj({"id":enum(ids),"verdict":Q,
        "reason":S,"missing_aliases":array(S)}),len(ids))})
def sentences_schema(n):
    return obj({"sentences":array(S,n)})
def quality_schema(ids):
    return obj({"audits":array(obj({"id":enum(ids),
        "naturalness":{"type":"integer","minimum":1,"maximum":5},
        **{k:Q for k in ("facts","form","style","discriminative","exposure")},
        "reason":S}),len(ids))})
def duplicate_schema(ids):
    return obj({"decisions":array(obj({"id":enum(ids),"verdict":D,
        "reason":S}),len(ids))})
# 送信案（既存bodyへ追加するだけ。既存送信intentは変更禁止）
# body["text"]={"format":{"type":"json_schema","name":"probe_duplicate_v1",
#                        "strict":True,"schema":duplicate_schema(expected_ids)}}
```

X/Y生成は同じschemaを件数別に使用。X/Y監査は同じschemaを期待ID別に使用。Probe探索/確認は同じschemaを別requestで使用し独立生成を維持。ID enumと配列長だけではID一意性は保証しないためローカルのCounter照合・重複JSONキー拒否が必須。文字列の非空・正規化・禁止語、事実性、長さ、自然さ、意味重複、分割独立、人手判定、候補順位、最大再生成回数は既存ローカル検査で維持。schemaが拒否される場合は黙ってJSON mode/plain textにfallbackしない。後工程06/07/10/11等は担当別契約を確認した上で別途schema化（原回答など自由文そのものが研究対象なら構造制約を加えない）。

### 3. 費用・研究条件
現行runのmanifest記録単価は2h入力0.07/出力0.35 USD/百万token、予約0.10/0.50。公式Background guideは対象2hでStandard比30%割引と記載。schema分の入力増加・制約生成の出力/推論token差、遅延は未計測。例えば仮に1リクエスト当たり追加入力500 tokenなら123件で61,500 token、現行記録単価で約0.004305 USD増（実測ではない、出力差を含まない）。schema込みの正式input countが利用可能かSDK/endpointを確認し、不可能ならbody全体を含む保守的上限を設計・検証。予約・実usage・上限超過・費用推定を記録し、20h/24h停止・共有待機枠・予算を緩めない。毎回異なるID enumはschemaサイズやキャッシュ効率に影響し得る。モデル・reasoning effort・プロンプト意味・監査判定は変更しない。ただし出力制約そのものが生成分布に影響し得るため、現runの未送信要求に無断適用しない。新run/明示された境界でschema版を固定し、同条件で比較検証する。既存要求・応答・費用・研究データを保持する。

### 4. 異常隔離・一括診断
transport状態（未送信/queued/in_progress/completed/incomplete/failed/ambiguous）とsemantic状態（未検証/valid/invalid/quarantined/recovered/human_wait）を分離。completedは監査合格ではない。検証順は原ファイルhash、要求と応答ID/usage、API終了状態・refusal、重複キーを拒否する厳密JSON解析、schema、ID多重集合、研究基準。エラー分類は transport_unknown/refusal/incomplete/json_syntax/duplicate_key/schema_shape/field_type/enum/id_missing/id_extra/id_duplicate/marker/integrity/quality_fail。quality_failは研究上の通常結果であり形式異常と混ぜない。異常時は原応答とエラー分類・request/response ID・hash・schema版を追記型隔離記録に保存し、その依存工程を停止。無関係の保存済み応答は読み取り専用で全件診断できるようにする。自動再送・自動補完・任意JSON抽出をしない。新規投入停止は安全側に倒し、既存稼働ジョブの回収方針はMASTER承認で決定。結果CSVと要約MDを出す。実行時と一括診断の検査を同じ純粋関数に揃える。

### 5. 承認済み復旧ルール台帳
既存M013はY全期待ID各1件+Xのみ1件を除外する承認済み規則で、実際にc01-01/c01-02の2件に適用済み。M015はdup-0015の末尾文字列除外、M017はdup-0021のIDキー形式変換。詳細hashは監査CSV。将来台帳は rule_id/version、run_id、step、request_id、原応答SHA-256、元schema/期待ID hash、許可する決定的変換の種類、承認ID・証拠参照、承認日時、変換後hash、状態を持つ。M013の既存一般規則は勝手に変更せず、過去適用履歴を明示的に移録する。新規ルールは個別原応答に限定し、既知の変換種類だけを列挙型で実装、任意コード・正規表現による広範な除去は不可。台帳は追記型、原文/変換後/差分/理由/全検査結果を新成果物に保存。既存成果物は変更禁止。同じ入力・規則で同じ出力hashとなることを検証。承認の真正性はMASTERレビュー済みコミットと承認記録で確認する。

### 6. 固定SHA移行を最小化する案
現行固定SHAを勝手に変えない。まず別PRで決定的な復旧エンジンと台帳のschema/検証器を導入し、MASTER既存移行機構で一度だけ承認移行。その後、既に実装済みの変換種類についてはレビュー済み台帳を別の固定revision/hashとしてrunに追記参照する設計を検討する（未承認・未実装）。固定コード、元要求schema、既存manifest、過去履歴の不変性、single writer、SQLite/native Git同期の整合性を維持し、台帳revisionの変更もMASTERの明示承認・監査対象とする。新変換種類や研究条件の変更は引き続きコードSHA移行を要する。台帳が検証不能、原応答hash不一致、変換後不正なら停止。ローカルで既存API結果の再利用のみ行い、providerへ再送しない。

### 7. 共通基盤への導入範囲（MASTER別PR）
- phase1_runtime: requestへschema名/版/hash/期待ID・件数を渡す契約、保存済み要求優先、共通厳密検証。
- batch_api_client: request builder・body/hash・intent・正規化・token予約、standard/batch/backgroundのbody同一性。
- background_api: schema込みtoken計数と予約、SDKのtext.format/background_options対応、終端/refusal分類。
- checkpoint/validation/storage: 隔離記録・承認台帳の追記型artifact、schema/台帳hash、単一writer/復元・移行の検証。
- 01/02: 現行promptと出力契約に合わせたschema builder、既存品質検査の維持。
- 設定/Notebook/実行ガイド: 明示ゲート・schema版固定、承認済みrunのみ有効化。共有契約変更はMASTERのみ。
以上は設計案であり、このPRでは一切実装しない。

### 8. 回帰テストと導入ゲート
無課金テスト: 5schemaの正常/型/欠損/余分/enum/件数/ID重複・欠落、JSON重複キー・非標準定数・マーカー・refusal/incomplete・不明状態、原文/正規化不一致、hash/改竄、台帳の無承認・別run/別ID/別hash、同一入力の決定性、既存M013/015/017 fixture、API再送防止、旧成果物不変、複数tick/再起動/同期競合、schema込み予約・予算・20h/24h・各transport bodyの同一性。123件の既存fixtureをread-only再検証する。MASTER許可後のみ別runの小規模実API比較（5種類、Luna medium 2h、同一研究条件でplain/strict、成功率・意味品質・token・費用・遅延を記録）。予算・件数・採用基準は事前承認。現在の統合試験の再開条件とは分離し、M017限定復旧のCI・レビュー・固定SHA移行・実行承認を先行できる。
