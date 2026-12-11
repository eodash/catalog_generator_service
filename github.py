import requests
import time
import threading
from typing import Dict, Any, List, Optional

class GitHubClient:
    def __init__(self, token: str = None, cache_ttl: float = 60.0, request_timeout: float = 30.0):
        self.token = token
        self.base_url = "https://api.github.com"
        self.cache_ttl = cache_ttl
        self.request_timeout = request_timeout
        self._pr_info_cache: Dict[tuple, tuple[float, Dict[str, Any]]] = {}
        self._pr_files_cache: Dict[tuple, tuple[float, List[str]]] = {}
        self._cache_lock = threading.Lock()

    def _get_headers(self):
        headers = {}
        if self.token:
            # Strip to ensure no accidental newlines from env vars, and use Bearer
            headers["Authorization"] = f"Bearer {self.token.strip()}"
        return headers

    def _prune_expired_cache(self, now: float):
        expired_info = [k for k, (t, _) in self._pr_info_cache.items() if now - t >= self.cache_ttl]
        for k in expired_info:
            self._pr_info_cache.pop(k, None)
        expired_files = [k for k, (t, _) in self._pr_files_cache.items() if now - t >= self.cache_ttl]
        for k in expired_files:
            self._pr_files_cache.pop(k, None)

    def invalidate_cache(self, owner: str, repo: str, pull_number: int):
        key = (owner, repo, pull_number)
        with self._cache_lock:
            self._pr_info_cache.pop(key, None)
            self._pr_files_cache.pop(key, None)

    def get_pr_info(self, owner: str, repo: str, pull_number: int, force_refresh: bool = False) -> Dict[str, Any]:
        key = (owner, repo, pull_number)
        now = time.time()

        with self._cache_lock:
            self._prune_expired_cache(now)
            if not force_refresh and key in self._pr_info_cache:
                cached_time, cached_val = self._pr_info_cache[key]
                if now - cached_time < self.cache_ttl:
                    return cached_val

        url = f"{self.base_url}/repos/{owner}/{repo}/pulls/{pull_number}"
        try:
            response = requests.get(url, headers=self._get_headers(), timeout=self.request_timeout)
            response.raise_for_status()
            data = response.json()
            with self._cache_lock:
                self._pr_info_cache[key] = (now, data)
            return data
        except requests.exceptions.Timeout as e:
            raise Exception(f"GitHub API timed out after {self.request_timeout}s fetching {url}") from e
        except requests.exceptions.HTTPError as e:
            raise Exception(f"GitHub API Error for {url}: {response.status_code} - {response.text}") from e
        except requests.exceptions.RequestException as e:
            raise Exception(f"GitHub API connection failed for {url}: {e}") from e

    def get_head_info(self, pr_info: Dict[str, Any]) -> Dict[str, str]:
        return {
            "ref": pr_info["head"]["ref"],
            "sha": pr_info["head"]["sha"],
            "clone_url": pr_info["head"]["repo"]["clone_url"]
        }

    def get_pr_files(self, owner: str, repo: str, pull_number: int, force_refresh: bool = False) -> list[str]:
        key = (owner, repo, pull_number)
        now = time.time()

        with self._cache_lock:
            self._prune_expired_cache(now)
            if not force_refresh and key in self._pr_files_cache:
                cached_time, cached_val = self._pr_files_cache[key]
                if now - cached_time < self.cache_ttl:
                    return cached_val

        url = f"{self.base_url}/repos/{owner}/{repo}/pulls/{pull_number}/files"
        headers = self._get_headers()
        
        files = []
        params = {"per_page": 100, "page": 1}
        try:
            while True:
                response = requests.get(url, headers=headers, params=params, timeout=self.request_timeout)
                response.raise_for_status()
                page_files = response.json()
                if not page_files:
                    break
                files.extend([f["filename"] for f in page_files])
                if "next" not in response.links:
                    break
                params["page"] += 1

            with self._cache_lock:
                self._pr_files_cache[key] = (now, files)
            return files
        except requests.exceptions.Timeout as e:
            raise Exception(f"GitHub API timed out after {self.request_timeout}s fetching files for PR {pull_number}") from e
        except requests.exceptions.HTTPError as e:
            raise Exception(f"GitHub API Error for {url}: {response.status_code} - {response.text}") from e
        except requests.exceptions.RequestException as e:
            raise Exception(f"GitHub API connection failed for {url}: {e}") from e
