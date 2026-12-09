import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class GitHubCollector:
    BASE_URL = "https://api.github.com"

    def __init__(self, repo: str, token: str | None = None) -> None:
        self.repo = repo
        self.token = token or os.getenv("GITHUB_TOKEN")

    def _request(self, endpoint: str, params: dict[str, Any] | None = None) -> Any:
        url = endpoint if endpoint.startswith("http") else f"{self.BASE_URL}{endpoint}"
        if params:
            query = urllib.parse.urlencode(params)
            url = f"{url}?{query}"

        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "PUCMinas-GraphTheory-Project",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"

        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                remaining = resp.headers.get("X-RateLimit-Remaining")
                if remaining is not None and int(remaining) < 10:
                    reset_ts = int(resp.headers.get("X-RateLimit-Reset", time.time() + 60))
                    wait_sec = max(1, reset_ts - int(time.time()) + 2)
                    print(f"[RateLimit] Poucas requisições restantes. Aguardando {wait_sec}s...")
                    time.sleep(wait_sec)
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"Erro HTTP {e.code} ao acessar {url}: {body[:200]}") from e

    @staticmethod
    def _extract_user(user_obj: dict[str, Any] | None) -> str | None:
        if not user_obj:
            return None
        login = user_obj.get("login")
        user_type = user_obj.get("type", "")
        if not login or user_type == "Bot" or login.endswith("[bot]"):
            return None
        return login

    def collect(self, max_items: int = 120, output_path: str = "data/raw_interactions.json") -> dict[str, Any]:
        """Coleta issues e pull requests fechados/abertos recentes com suas interações."""
        print(f"Iniciando coleta do repositório '{self.repo}' (alvo: {max_items} itens)...")
        items: list[dict[str, Any]] = []
        page = 1

        while len(items) < max_items:
            per_page = min(100, max_items - len(items))
            batch = self._request(
                f"/repos/{self.repo}/issues",
                {"state": "all", "per_page": per_page, "page": page, "sort": "updated", "direction": "desc"},
            )
            if not batch:
                break
            items.extend(batch)
            page += 1

        records: list[dict[str, Any]] = []
        total = len(items)

        for idx, item in enumerate(items, start=1):
            number = item["number"]
            is_pr = "pull_request" in item
            author = self._extract_user(item.get("user"))
            closed_by = self._extract_user(item.get("closed_by"))

            # Coleta comentários da issue ou PR
            comments_raw = self._request(f"/repos/{self.repo}/issues/{number}/comments", {"per_page": 100})
            commenters: list[str] = []
            for c in comments_raw:
                u = self._extract_user(c.get("user"))
                if u:
                    commenters.append(u)

            reviewers: list[str] = []
            merged_by: str | None = None

            if is_pr:
                pr_detail = self._request(f"/repos/{self.repo}/pulls/{number}")
                merged_by = self._extract_user(pr_detail.get("merged_by"))

                reviews_raw = self._request(f"/repos/{self.repo}/pulls/{number}/reviews", {"per_page": 100})
                for r in reviews_raw:
                    u = self._extract_user(r.get("user"))
                    if u:
                        reviewers.append(u)

            records.append(
                {
                    "number": number,
                    "title": item.get("title", ""),
                    "is_pr": is_pr,
                    "state": item.get("state"),
                    "author": author,
                    "closed_by": closed_by,
                    "merged_by": merged_by,
                    "commenters": commenters,
                    "reviewers": reviewers,
                }
            )

            if idx % 20 == 0 or idx == total:
                print(f"  Progresso: {idx}/{total} itens processados...")

        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        payload = {
            "repo": self.repo,
            "collected_count": len(records),
            "records": records,
        }
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        print(f"Coleta concluída e salva em '{output_path}'.")
        return payload