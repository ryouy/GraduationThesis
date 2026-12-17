"""GitHubへの一括・追記型保存。通常GitとReleasesを分ける。"""
import base64
import hashlib
import json
import time
from pathlib import Path
from urllib.parse import quote, urlsplit
import requests
from .validation import safe_path, sha256
from .rate_limit import RateLimitError

class HeadConflict(RuntimeError):
    """保存前または明示的な非fast-forward競合。結果不明とは区別。"""

class GitHubError(RuntimeError):
    def __init__(self, status, operation):
        self.status = status
        super().__init__(f"GitHub {operation}: HTTP {status}")

def git_blob_sha(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()

class GitHubStorage:
    def __init__(self, repository, token, limiter, *, branch="main", session=None, retries=5):
        if not token:
            raise ValueError("GITHUB_RESULTS_TOKENが必要")
        self.base = "https://api.github.com/repos/" + repository
        self.repository, self.branch = repository, branch
        self.limiter, self.retries = limiter, min(5, retries)
        self.session = session or requests.Session()
        self._tree_cache = {}
        self._asset_cache = {}
        self._release_cache = {}
        # Immutable content-addressed reads are safe to reuse in this session.
        self._content_cache = {}
        self._download_cache = {}
        self.headers = {"Authorization": "Bearer "+token, "Accept": "application/vnd.github+json",
                        "X-GitHub-Api-Version": "2022-11-28"}

    def _wait_capacity(self, count=1, *, reserve=False):
        """Preserve the rolling 60-minute cap by pacing, not bypassing, API calls.

        Interrupting this wait is safe: prior checkpoint commits and the
        persistent rate-limit ledger are left intact.
        """
        while True:
            try:
                self.limiter.require_capacity(count, reserve=reserve)
                return
            except RateLimitError:
                delay = self.limiter.wait_seconds(count, reserve=reserve)
                if delay <= 0:
                    raise
                from .rate_limit import format_jst
                print(f"GitHub API枠回復待ち: {delay:.0f}秒 "
                      f"(再開目安 {format_jst(self.limiter.clock()+delay)})。"
                      " 保存済み03成果物は保持します。", flush=True)
                self.limiter.sleep(delay+1)

    def _request(self, method, path, *, reserve=False, expected=(200,), retry_safe=None, headers=None, **kwargs):
        url = path if path.startswith("https://") else self.base+path
        host = urlsplit(url).hostname
        if host not in {"api.github.com", "uploads.github.com"}:
            raise ValueError("許可されていないGitHub APIホスト")
        safe = method == "GET" if retry_safe is None else retry_safe
        for attempt in range(self.retries+1):
            self._wait_capacity(reserve=reserve)
            self.limiter.acquire(reserve=reserve)
            try:
                response = self.session.request(method, url, headers={**self.headers, **(headers or {})},
                                                timeout=(15,180), allow_redirects=False, **kwargs)
            except requests.RequestException as exc:
                if not safe or attempt == self.retries:
                    raise GitHubError(0, method) from None
                time.sleep(min(2**attempt, 60))
                continue
            self.limiter.observe(response.headers)
            if response.status_code in expected:
                return response
            transient = response.status_code in {429,500,502,503,504}
            if response.status_code == 403 and ("Retry-After" in response.headers or response.headers.get("X-RateLimit-Remaining") == "0"):
                transient = True
            if not safe or not transient or attempt == self.retries:
                raise GitHubError(response.status_code, method)
            # 枠が停止中なら次のacquireで安全に停止する。
            time.sleep(min(2**attempt,60))
        raise AssertionError("unreachable")

    def get_json(self, path, *, reserve=False):
        return self._request("GET", path, reserve=reserve).json()

    def head(self, *, reserve=False):
        return self.get_json("/git/ref/heads/"+quote(self.branch,safe=""), reserve=reserve)["object"]["sha"]

    def read_bytes(self, path, *, ref=None, reserve=False, missing_ok=False):
        path = safe_path(path)
        # Cache only a full 40-character immutable commit reference. Branch
        # references may change and must never serve stale manifests.
        immutable = isinstance(ref, str) and len(ref) == 40 and all(c in "0123456789abcdef" for c in ref)
        cache_key = (ref, path) if immutable else None
        if cache_key is not None and cache_key in self._content_cache:
            raw = self._content_cache[cache_key]
            if raw is None and not missing_ok:
                raise RuntimeError("cached missing Git artifact: " + path)
            return raw
        # Public immutable Git commit blobs are retrieved from the raw content
        # endpoint, not GitHub's quota-limited REST Contents API. All callers
        # still verify recorded SHA256 / Git blob hashes before using data.
        # Never send the GitHub authorization header to this host.
        if immutable:
            raw_url = ("https://raw.githubusercontent.com/" + self.repository +
                       "/" + ref + "/" + quote(path,safe="/"))
            try:
                raw_response = requests.get(raw_url,timeout=(15,180),
                                            allow_redirects=False)
                if raw_response.status_code == 200:
                    raw = raw_response.content
                    self._content_cache[cache_key] = raw
                    return raw
                # Do not interpret unexpected CDN failures as a missing file:
                # fallback to the authenticated, quota-accounted REST request.
            except requests.RequestException:
                pass
        response = self._request("GET", "/contents/"+quote(path,safe="/"),
                                 params={"ref":ref or self.branch}, reserve=reserve,
                                 expected=(200,404) if missing_ok else (200,),
                                 headers={"Accept":"application/vnd.github.raw+json"})
        raw = None if response.status_code == 404 else response.content
        if cache_key is not None:
            self._content_cache[cache_key] = raw
        return raw

    def tree_blobs(self, ref):
        """固定コミットのGitツリーを一括取得。truncated時は個別検証へフォールバック。"""
        if ref not in self._tree_cache:
            commit=self.get_json("/git/commits/"+ref)
            result=self.get_json("/git/trees/"+commit["tree"]["sha"]+"?recursive=1")
            self._tree_cache[ref]=None if result.get("truncated") else {
                x["path"]:x["sha"] for x in result["tree"] if x["type"]=="blob"}
        return self._tree_cache[ref]

    def verify_git(self, artifact, ref):
        if artifact.get("git_blob_sha"):
            blobs=self.tree_blobs(ref)
            if blobs is not None:
                return blobs.get(artifact["path"])==artifact["git_blob_sha"]
        data=self.read_bytes(artifact["path"],ref=ref)
        return len(data)==artifact["bytes"] and sha256(data)==artifact["sha256"]

    def download_artifact(self, artifact):
        """Read either a legacy release asset or a validated ZIP member."""
        if artifact["kind"] != "release":
            raise ValueError("release artifact required")
        raw = self.download_asset(artifact["asset_id"])
        if "member" not in artifact:
            if len(raw)!=artifact["bytes"] or sha256(raw)!=artifact["sha256"]:
                raise RuntimeError("release SHA256 mismatch")
            return raw
        import io, zipfile
        if (len(raw)!=artifact["archive_bytes"] or
                sha256(raw)!=artifact["archive_sha256"]):
            raise RuntimeError("release archive SHA256 mismatch")
        with zipfile.ZipFile(io.BytesIO(raw),"r") as archive:
            member=artifact["member"]
            if member not in archive.namelist():
                raise RuntimeError("missing release archive member")
            data=archive.read(member)
        if len(data)!=artifact["bytes"] or sha256(data)!=artifact["sha256"]:
            raise RuntimeError("release member SHA256 mismatch")
        return data

    def verify_release(self, artifact):
        tag=artifact["tag"]
        if tag not in self._asset_cache:
            rel=self.get_json("/releases/tags/"+quote(tag,safe=""))
            self._asset_cache[tag]={x["id"]:x for x in self.assets(rel["id"],reserve=False)}
        asset=self._asset_cache[tag].get(artifact["asset_id"])
        expected_bytes=artifact.get("archive_bytes",artifact["bytes"])
        expected_digest=artifact.get("archive_sha256",artifact["sha256"])
        if asset is None or asset["size"]!=expected_bytes or asset.get("state")!="uploaded":
            return False
        if asset.get("digest") and asset["digest"]!="sha256:"+expected_digest:
            return False
        if "member" in artifact:
            self.download_artifact(artifact)
            return True
        if asset.get("digest"):
            return True
        return sha256(self.download_asset(artifact["asset_id"],reserve=False))==artifact["sha256"]

    def commit_batch(self, files, *, expected_head, message, reserve=True):
        """content-addressed Git blobs + tree + commit + 非force ref更新。全ファイル同一コミット。
        呼出し側はmanifestで不変ファイルを検査し、expected_headを固定する。
        """
        if not files:
            raise ValueError("空の保存")
        # UTF-8は1回のtree生成に集約。バイナリのみ個別blob。
        entries=[]
        binary=[]
        expected={}
        for name,data in sorted(files.items()):
            if not isinstance(data,bytes) or len(data)>10_000_000:
                raise ValueError("通常Gitには10MB以下のbytesのみ保存")
            name=safe_path(name)
            expected[name]=git_blob_sha(data)
            entry={"path":name,"mode":"100644","type":"blob"}
            try:
                entry["content"]=data.decode("utf-8")
            except UnicodeDecodeError:
                binary.append((entry,data))
            entries.append(entry)
        self._wait_capacity(len(binary)+7,reserve=reserve)
        actual=self.head(reserve=reserve)
        if actual!=expected_head:
            raise HeadConflict("HEAD変更。保存前の競合")
        parent=self.get_json("/git/commits/"+actual,reserve=reserve)
        for entry,data in binary:
            result=self._request("POST","/git/blobs",reserve=reserve,expected=(201,),retry_safe=True,
                                  json={"encoding":"base64","content":base64.b64encode(data).decode()}).json()
            if result["sha"]!=expected[entry["path"]]:
                raise RuntimeError("blob SHA不一致")
            entry["sha"]=result["sha"]
        tree=self._request("POST","/git/trees",reserve=reserve,expected=(201,),retry_safe=True,
                           json={"base_tree":parent["tree"]["sha"],"tree":entries}).json()["sha"]
        # 公開する前に実際のtreeが期待したblobを指すか照合する。
        verified=self.get_json("/git/trees/"+tree+"?recursive=1",reserve=reserve)
        if verified.get("truncated"):
            # 再帰ツリーはGitHub APIの件数/サイズ上限で切り詰められる。
            # その場合は非再帰ツリーで保存対象のパスだけを辿り、全blobを照合する。
            # 非再帰応答も切り詰められた場合は必ず停止する。
            tree_cache = {}
            def children(tree_sha):
                if tree_sha not in tree_cache:
                    result = self.get_json("/git/trees/" + tree_sha, reserve=reserve)
                    if result.get("truncated"):
                        raise RuntimeError("Git treeの非再帰照合も不完全")
                    tree_cache[tree_sha] = {
                        item["path"]: item for item in result["tree"]
                    }
                return tree_cache[tree_sha]
            for name, digest in expected.items():
                current = tree
                parts = name.split("/")
                for part in parts[:-1]:
                    entry = children(current).get(part)
                    if not entry or entry["type"] != "tree":
                        raise RuntimeError("保存treeのディレクトリが不一致: " + name)
                    current = entry["sha"]
                entry = children(current).get(parts[-1])
                if not entry or entry["type"] != "blob" or entry["sha"] != digest:
                    raise RuntimeError("保存treeのblob SHA不一致: " + name)
            # 全体のblob辞書は取得できていないので後続キャッシュへ流用しない。
            actual_blobs = None
        else:
            actual_blobs = {x["path"]: x["sha"] for x in verified["tree"] if x["type"] == "blob"}
            if any(actual_blobs.get(name) != digest for name, digest in expected.items()):
                raise RuntimeError("保存treeのblob SHA不一致")
        commit = self._request("POST","/git/commits",reserve=reserve,expected=(201,),
                               json={"message":message,"tree":tree,"parents":[actual]}).json()["sha"]
        try:
            self._request("PATCH","/git/refs/heads/"+quote(self.branch,safe=""),reserve=reserve,
                          json={"sha":commit,"force":False})
        except GitHubError as exc:
            # 応答喪失と明示的な非fast-forward拒否を区別する。
            latest=self.head(reserve=reserve)
            if latest != commit:
                if exc.status in {409,422} and latest != actual:
                    raise HeadConflict("HEAD変更。非fast-forward拒否") from exc
                raise
        if self.head(reserve=reserve) != commit:
            raise RuntimeError("保存HEADの確認失敗。再開時に照合してください")
        self._tree_cache = {commit:actual_blobs} if actual_blobs is not None else {}
        # Reuse just-committed immutable bytes for immediate checkpoint
        # verification; all were already checked against Git blob SHA.
        for name, data in files.items():
            self._content_cache[(commit, safe_path(name))] = data
        return commit

    def release(self, tag, *, reserve=True):
        # A single writer uses an immutable release ID during this session.
        # Cache only validated responses, never 404s or failed requests.
        if tag in self._release_cache:
            return self._release_cache[tag]
        path="/releases/tags/"+quote(tag,safe="")
        r=self._request("GET",path,reserve=reserve,expected=(200,404))
        if r.status_code==200:
            rel=r.json()
        else:
            # POSTの応答喪失・競合時はタグを再照会してから次の判断。
            try:
                rel=self._request("POST","/releases",reserve=reserve,expected=(201,),
                                  json={"tag_name":tag,"target_commitish":self.branch,"name":tag,
                                        "draft":False,"prerelease":True}).json()
            except GitHubError:
                r=self._request("GET",path,reserve=reserve,expected=(200,404))
                if r.status_code!=200:
                    raise
                rel=r.json()
        self._release_cache[tag]=rel
        return rel

    def assets(self, release_id, *, reserve=True):
        items=[]
        for page in range(1,11):
            batch=self._request("GET",f"/releases/{release_id}/assets",reserve=reserve,
                                params={"per_page":100,"page":page}).json()
            items.extend(batch)
            if len(batch)<100:
                return items
        raise RuntimeError("Release asset上限に接近。別Releaseへ分割")

    def download_asset(self, asset_id, *, reserve=True):
        asset_id = int(asset_id)
        if asset_id in self._download_cache:
            return self._download_cache[asset_id]
        r=self._request("GET",f"/releases/assets/{int(asset_id)}",reserve=reserve,
                        headers={"Accept":"application/octet-stream"},expected=(200,302,303,307))
        if r.status_code==200:
            if "application/json" in r.headers.get("Content-Type",""):
                raise RuntimeError("asset本体ではなくメタデータを受信")
            self._download_cache[asset_id] = r.content
            return r.content
        # 署名付きURLへ認証ヘッダを転送しない。保守的にこの転送も枠へ計上。
        url=r.headers["Location"]
        if urlsplit(url).scheme!="https":
            raise RuntimeError("安全でないダウンロードURL")
        self._wait_capacity(reserve=reserve)
        self.limiter.acquire(reserve=reserve)
        response=requests.get(url,timeout=(15,180),allow_redirects=False)
        if response.status_code!=200:
            raise GitHubError(response.status_code,"asset download")
        self._download_cache[asset_id] = response.content
        return response.content

    def upload_asset(self, tag, logical_name, data, *, reserve=True):
        if not isinstance(data,bytes) or len(data)>1_000_000_000:
            raise ValueError("assetは1GB以下に分割")
        digest=sha256(data)
        name=digest+"-"+Path(logical_name).name
        if not name.isascii() or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-" for c in name):
            raise ValueError("asset名はASCII英数・._-のみ")
        rel=self.release(tag,reserve=reserve)
        def existing(*, refresh=False):
            if refresh or tag not in self._asset_cache:
                listed=self.assets(rel["id"],reserve=reserve)
                self._asset_cache[tag]={a["id"]:a for a in listed}
            current=self._asset_cache[tag]
            hit=next((a for a in current.values() if a["name"]==name),None)
            return hit,len(current)
        hit,count=existing()
        if hit is None:
            if count>=900:
                raise RuntimeError("900 asset到達。別Releaseに分割")
            try:
                hit=self._request("POST",rel["upload_url"].split("{")[0],reserve=reserve,expected=(201,),
                                  params={"name":name},headers={"Content-Type":"application/octet-stream"},data=data).json()
            except GitHubError:
                hit,_=existing(refresh=True)
                if hit is None:
                    raise
        if hit["size"]!=len(data) or hit.get("state")!="uploaded":
            raise RuntimeError("既存assetが不完全。上書きせず手動確認")
        # API digestが存在すれば照合、それ以外は本体を取得して確認。
        if hit.get("digest"):
            if hit["digest"]!="sha256:"+digest:
                raise RuntimeError("asset digest不一致")
        elif sha256(self.download_asset(hit["id"],reserve=reserve))!=digest:
            raise RuntimeError("asset hash不一致")
        self._asset_cache[tag][hit["id"]]=hit
        # Newly uploaded bytes have already passed size and digest validation.
        # Avoid downloading them again during 03/04 post-commit verification.
        self._download_cache[hit["id"]] = data
        return {"kind":"release","tag":tag,"asset_id":hit["id"],"name":name,"sha256":digest,"bytes":len(data)}

