try:
    import pytest
except ImportError:
    pytest = None
import sys
import os

# Add the project root to the Python path so modules can be found
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from github import GitHubClient

def test_github_head_info():
    client = GitHubClient()
    mock_pr_info = {
        "head": {
            "ref": "feature-branch",
            "sha": "abc123sha",
            "repo": {
                "clone_url": "https://github.com/owner/repo.git"
            }
        }
    }
    head_info = client.get_head_info(mock_pr_info)
    assert head_info["ref"] == "feature-branch"
    assert head_info["sha"] == "abc123sha"
    assert head_info["clone_url"] == "https://github.com/owner/repo.git"

def test_override_endpoints_logic(tmp_path):
    # Mocking the override_endpoints logic from generator.py
    from generator import CatalogGenerator
    import json
    import os

    catalogs_dir = tmp_path / "catalogs"
    catalogs_dir.mkdir()
    catalog_file = catalogs_dir / "test.json"
    
    original_data = {
        "id": "test",
        "endpoint": "http://original.com"
    }
    with open(catalog_file, 'w') as f:
        json.dump(original_data, f)
    
    generator = CatalogGenerator(cache_dir=str(tmp_path / "cache"))
    generator._update_catalogs_config(str(tmp_path), "http://service.com/", [])
    
    with open(catalog_file, 'r') as f:
        updated_data = json.load(f)
    
    assert updated_data["endpoint"] == "http://service.com/"

def test_resolve_modified_names_indicator_change(tmp_path):
    from generator import CatalogGenerator
    import json

    indicators_dir = tmp_path / "indicators"
    indicators_dir.mkdir()
    ind_file = indicators_dir / "my_indicator.json"
    ind_data = {
        "Name": "my_indicator",
        "Collections": ["child_coll_1", "child_coll_2"]
    }
    with open(ind_file, 'w') as f:
        json.dump(ind_data, f)

    generator = CatalogGenerator(cache_dir=str(tmp_path / "cache"))
    pr_files = ["indicators/my_indicator.json"]

    modified_names, names_to_add = generator.resolve_modified_names(str(tmp_path), pr_files)
    assert set(modified_names) == {"my_indicator"}
    assert set(names_to_add) == {"my_indicator"}

def test_resolve_modified_names_collection_change_reverse_lookup(tmp_path):
    from generator import CatalogGenerator
    import json

    indicators_dir = tmp_path / "indicators"
    indicators_dir.mkdir()
    ind_file = indicators_dir / "parent_indicator.json"
    ind_data = {
        "Name": "parent_indicator",
        "Collections": ["sub_coll_a"]
    }
    with open(ind_file, 'w') as f:
        json.dump(ind_data, f)

    collections_dir = tmp_path / "collections"
    collections_dir.mkdir()
    coll_file = collections_dir / "sub_coll_a.json"
    coll_data = {"Name": "sub_coll_a"}
    with open(coll_file, 'w') as f:
        json.dump(coll_data, f)

    generator = CatalogGenerator(cache_dir=str(tmp_path / "cache"))
    pr_files = ["collections/sub_coll_a.json"]

    modified_names, names_to_add = generator.resolve_modified_names(str(tmp_path), pr_files)
    # sub_coll_a is part of parent_indicator and not in catalog config, so map to parent_indicator
    assert set(modified_names) == {"parent_indicator"}
    assert set(names_to_add) == {"parent_indicator"}

def test_resolve_modified_names_collection_change_explicit_in_catalog(tmp_path):
    from generator import CatalogGenerator
    import json

    catalogs_dir = tmp_path / "catalogs"
    catalogs_dir.mkdir()
    with open(catalogs_dir / "cat.json", 'w') as f:
        json.dump({"id": "cat", "collections": ["explicit_coll"]}, f)

    collections_dir = tmp_path / "collections"
    collections_dir.mkdir()
    with open(collections_dir / "explicit_coll.json", 'w') as f:
        json.dump({"Name": "explicit_coll"}, f)

    generator = CatalogGenerator(cache_dir=str(tmp_path / "cache"))
    pr_files = ["collections/explicit_coll.json"]

    modified_names, names_to_add = generator.resolve_modified_names(str(tmp_path), pr_files)
    assert set(modified_names) == {"explicit_coll"}
    assert set(names_to_add) == {"explicit_coll"}

def test_resolve_modified_names_catalog_change(tmp_path, monkeypatch):
    from generator import CatalogGenerator
    import json

    catalogs_dir = tmp_path / "catalogs"
    catalogs_dir.mkdir()
    cat_file = catalogs_dir / "main_cat.json"
    cat_data = {
        "id": "main",
        "collections": ["coll_1", "coll_2"]
    }
    with open(cat_file, 'w') as f:
        json.dump(cat_data, f)

    generator = CatalogGenerator(cache_dir=str(tmp_path / "cache"))
    pr_files = ["catalogs/main_cat.json"]

    # Case 1: No new collections added (e.g. catalog metadata edit) -> does NOT rebuild existing collections
    modified_names, names_to_add = generator.resolve_modified_names(str(tmp_path), pr_files)
    assert modified_names == []
    assert names_to_add == []

    # Case 2: Git diff detects a newly added collection in catalog config
    monkeypatch.setattr(generator, "_get_added_collections_from_git", lambda ws, files: {"coll_new"})
    modified_names_added, names_to_add_added = generator.resolve_modified_names(str(tmp_path), pr_files)
    assert set(modified_names_added) == {"coll_new"}
    assert set(names_to_add_added) == {"coll_new"}

def test_resolve_modified_names_catalog_and_collection_combined(tmp_path):
    from generator import CatalogGenerator
    import json

    catalogs_dir = tmp_path / "catalogs"
    catalogs_dir.mkdir(parents=True)
    cat_file = catalogs_dir / "gtif-austria.json"
    # Pre-existing catalog has 70+ collections plus the new 'test' collection
    cat_data = {
        "id": "gtif-austria",
        "collections": ["existing_1", "existing_2", "existing_3", "test"]
    }
    with open(cat_file, "w") as f:
        json.dump(cat_data, f)

    collections_dir = tmp_path / "collections"
    collections_dir.mkdir(parents=True)
    with open(collections_dir / "test.json", "w") as f:
        json.dump({"Name": "test"}, f)

    generator = CatalogGenerator(cache_dir=str(tmp_path / "cache"))
    # PR changed both catalog config and the collection file
    pr_files = ["catalogs/gtif-austria.json", "collections/test.json"]

    modified_names, names_to_add = generator.resolve_modified_names(str(tmp_path), pr_files)
    # MUST only build 'test', NOT all existing_1, existing_2, existing_3
    assert set(modified_names) == {"test"}
    assert set(names_to_add) == {"test"}

def test_check_eodash_catalog_errors(tmp_path):
    from generator import CatalogGenerator, CatalogGenerationError
    import json

    generator = CatalogGenerator(cache_dir=str(tmp_path / "cache"))
    
    # Case 1: Error in stderr logs
    stderr_with_error = "2026-11-25 [error] Error processing indicator my_ind: 'Type'"
    with pytest.raises(CatalogGenerationError) if pytest else pytest_raises(CatalogGenerationError):
        generator._check_eodash_catalog_errors(str(tmp_path), ["my_ind"], "", stderr_with_error)

    # Case 2: No catalog.json generated
    with pytest.raises(CatalogGenerationError) if pytest else pytest_raises(CatalogGenerationError):
        generator._check_eodash_catalog_errors(str(tmp_path / "non_existent"), ["my_ind"], "", "")

    # Case 3: Empty catalog with no child links when modified_names requested
    build_dir = tmp_path / "build" / "cat_id"
    build_dir.mkdir(parents=True)
    catalog_file = build_dir / "catalog.json"
    with open(catalog_file, "w") as f:
        json.dump({"type": "Catalog", "links": [{"rel": "root", "href": "./catalog.json"}]}, f)

    with pytest.raises(CatalogGenerationError) if pytest else pytest_raises(CatalogGenerationError):
        generator._check_eodash_catalog_errors(str(tmp_path / "build"), ["my_ind"], "", "")

def test_sanitize_indicators_and_directory_filtering(tmp_path):
    from generator import CatalogGenerator
    import json

    # 1. Test indicator sanitization: removes empty strings, whitespace, and directory paths
    indicators_dir = tmp_path / "indicators"
    indicators_dir.mkdir(parents=True)
    ind_file = indicators_dir / "CCS-indicator-new.json"
    with open(ind_file, "w") as f:
        json.dump({
            "Name": "CCS-indicator-new",
            "Collections": ["", "  ", "collections/", "valid_coll"]
        }, f)

    generator = CatalogGenerator(cache_dir=str(tmp_path / "cache"))
    generator._sanitize_indicators_config(str(tmp_path))

    with open(ind_file, "r") as f:
        cleaned_ind = json.load(f)
    assert cleaned_ind["Collections"] == ["valid_coll"]

    # 2. Test directory paths in pr_files are filtered out
    collections_dir = tmp_path / "collections"
    collections_dir.mkdir(parents=True)
    # create valid file
    valid_file = collections_dir / "valid_coll.json"
    with open(valid_file, "w") as f:
        json.dump({"Name": "valid_coll"}, f)

    # pr_files contains directory 'collections/' and file 'collections/valid_coll.json'
    pr_files = ["collections/", "collections/valid_coll.json"]
    modified_names, names_to_add = generator.resolve_modified_names(str(tmp_path), pr_files)
    assert "" not in modified_names
    assert "collections" not in modified_names
    assert "collections/" not in modified_names
    # Per Rule 2: valid_coll belongs to CCS-indicator-new, so parent indicator is included
    assert "CCS-indicator-new" in modified_names

def test_negative_caching_behavior(tmp_path):
    from generator import CatalogGenerator, CatalogGenerationError
    import json
    import time

    cache_dir = tmp_path / "cache"
    cache_dir.mkdir()
    generator = CatalogGenerator(cache_dir=str(cache_dir), failure_ttl=60.0)

    workspace_path = generator.get_workspace_path("owner", "repo", 173)
    os.makedirs(workspace_path, exist_ok=True)
    failed_sha_file = os.path.join(workspace_path, ".failed_sha")

    # Write a failure for SHA "bad123"
    with open(failed_sha_file, "w") as f:
        json.dump({
            "sha": "bad123",
            "error_message": "Error processing collection in indicator CCS-indicator-new: [Errno 21] Is a directory: 'collections/'",
            "stderr": "Is a directory: 'collections/'",
            "timestamp": time.time(),
            "is_timeout": False
        }, f)

    # Calling generate with "bad123" should fail immediately with cached error without cloning/fetching
    with pytest.raises(CatalogGenerationError) if pytest else pytest_raises(CatalogGenerationError) as exc_info:
        generator.generate(
            clone_url="invalid://url",
            owner="owner",
            repo="repo",
            sha="bad123",
            pull_number=173,
            service_base_url="http://test/",
            pr_files=[],
            force_refresh=False
        )

    # Expired failure TTL should not block
    generator_short_ttl = CatalogGenerator(cache_dir=str(cache_dir), failure_ttl=0.01)
    time.sleep(0.02)
    # It should pass check_cached_failure because it expired (it will fail on invalid clone_url instead)
    try:
        generator_short_ttl.generate(
            clone_url="invalid://url",
            owner="owner",
            repo="repo",
            sha="bad123",
            pull_number=173,
            service_base_url="http://test/",
            pr_files=[],
            force_refresh=False
        )
    except CatalogGenerationError:
        pytest.fail("Should not have raised cached CatalogGenerationError after TTL expired")
    except Exception:
        # Expected to fail downstream on Git clone/fetch, NOT on cached error
        pass

def test_catalog_update_sanitizes_empty_and_directory_entries(tmp_path):
    from generator import CatalogGenerator
    import json

    catalogs_dir = tmp_path / "catalogs"
    catalogs_dir.mkdir(parents=True)
    cat_file = catalogs_dir / "cat.json"
    with open(cat_file, "w") as f:
        json.dump({
            "id": "cat",
            "collections": ["valid_1", "", "  ", "collections/", "indicators"]
        }, f)

    generator = CatalogGenerator(cache_dir=str(tmp_path / "cache"))
    generator._update_catalogs_config(str(tmp_path), "http://service.com/", ["valid_2", "", "  ", "collections/"])

    with open(cat_file, "r") as f:
        data = json.load(f)

    assert data["collections"] == ["valid_1", "valid_2"]

def test_github_client_caching_and_timeout(monkeypatch):
    import requests
    from github import GitHubClient

    client = GitHubClient(token="mock_token", cache_ttl=60.0, request_timeout=15.0)

    call_count = {"get": 0}

    class MockResponse:
        def __init__(self, data, links=None):
            self._data = data
            self.links = links or {}
            self.status_code = 200

        def json(self):
            return self._data

        def raise_for_status(self):
            pass

    def mock_requests_get(url, headers=None, params=None, timeout=None):
        assert timeout == 15.0
        call_count["get"] += 1
        if "files" in url:
            return MockResponse([{"filename": "collections/test.json"}])
        return MockResponse({
            "head": {
                "ref": "feature",
                "sha": "abc1234",
                "repo": {"clone_url": "https://github.com/mock/repo.git"}
            }
        })

    monkeypatch.setattr(requests, "get", mock_requests_get)

    # First call: hits mock HTTP
    info1 = client.get_pr_info("owner", "repo", 10)
    assert call_count["get"] == 1
    assert info1["head"]["sha"] == "abc1234"

    # Second call without refresh: uses cache
    info2 = client.get_pr_info("owner", "repo", 10)
    assert call_count["get"] == 1
    assert info2 == info1

    # Third call with force_refresh=True: hits mock HTTP again
    info3 = client.get_pr_info("owner", "repo", 10, force_refresh=True)
    assert call_count["get"] == 2

    # Test pr_files caching
    files1 = client.get_pr_files("owner", "repo", 10)
    assert call_count["get"] == 3
    assert files1 == ["collections/test.json"]

    files2 = client.get_pr_files("owner", "repo", 10)
    assert call_count["get"] == 3

    # Test cache invalidation
    client.invalidate_cache("owner", "repo", 10)
    files3 = client.get_pr_files("owner", "repo", 10)
    assert call_count["get"] == 4

def test_subprocess_timeout_handling(tmp_path, monkeypatch):
    import subprocess
    from generator import CatalogGenerator, CatalogGenerationError

    generator = CatalogGenerator(cache_dir=str(tmp_path / "cache"), timeout=1)
    workspace_path = generator.get_workspace_path("owner", "repo", 42)
    os.makedirs(workspace_path, exist_ok=True)

    # Mock Repo to bypass git clone/fetch
    class MockRepo:
        def __init__(self, *args, **kwargs):
            self.git = self
            self.remotes = self
            self.origin = self

        def reset(self, *args, **kwargs):
            pass

        def clean(self, *args, **kwargs):
            pass

        def fetch(self, *args, **kwargs):
            pass

        def checkout(self, *args, **kwargs):
            pass

        def close(self):
            pass

        @classmethod
        def clone_from(cls, *args, **kwargs):
            return cls()

    monkeypatch.setattr("generator.Repo", MockRepo)

    # Create dummy catalog directory and indicator file so modified_names is non-empty
    indicators_dir = os.path.join(workspace_path, "indicators")
    os.makedirs(indicators_dir, exist_ok=True)
    import json
    with open(os.path.join(indicators_dir, "test_ind.json"), "w") as f:
        json.dump({"Name": "test_ind"}, f)

    # Mock Popen to trigger TimeoutExpired
    class MockPopen:
        def __init__(self, *args, **kwargs):
            self.pid = 99999
            self.returncode = None

        def communicate(self, timeout=None):
            raise subprocess.TimeoutExpired(cmd="eodash_catalog", timeout=1)

    monkeypatch.setattr(subprocess, "Popen", MockPopen)
    monkeypatch.setattr(os, "killpg", lambda pgid, sig: None)
    monkeypatch.setattr(os, "getpgid", lambda pid: pid)

    with pytest.raises(CatalogGenerationError) if pytest else pytest_raises(CatalogGenerationError) as exc_info:
        generator.generate(
            clone_url="https://github.com/mock/repo.git",
            owner="owner",
            repo="repo",
            sha="timeout_sha",
            pull_number=42,
            service_base_url="http://localhost:8000/",
            pr_files=["indicators/test_ind.json"],
        )

    # Verify that .failed_sha was created with is_timeout=True
    failed_sha_file = os.path.join(workspace_path, ".failed_sha")
    assert os.path.exists(failed_sha_file)
    with open(failed_sha_file, "r") as f:
        data = json.load(f)
    assert data["sha"] == "timeout_sha"
    assert data["is_timeout"] is True
    assert "timed out" in data["error_message"].lower()

@pytest.mark.anyio if pytest else lambda f: f
def test_single_flight_coordination():
    import asyncio

    in_flight = {}
    lock = asyncio.Lock()
    call_counts = {"generate": 0}

    async def fake_generate(key):
        call_counts["generate"] += 1
        await asyncio.sleep(0.05)
        return f"result_for_{key}"

    async def request_generation(key):
        async with lock:
            if key in in_flight:
                task = in_flight[key]
            else:
                task = asyncio.create_task(fake_generate(key))
                in_flight[key] = task

                def _cleanup(t, k=key):
                    async def _remove():
                        async with lock:
                            if in_flight.get(k) is t:
                                in_flight.pop(k, None)
                    asyncio.create_task(_remove())

                task.add_done_callback(_cleanup)

        return await asyncio.shield(task)

    async def runner():
        # Fire 10 concurrent requests for the same key
        results = await asyncio.gather(*[request_generation("repo_pr1") for _ in range(10)])
        assert len(results) == 10
        assert all(r == "result_for_repo_pr1" for r in results)
        # Should only have called fake_generate ONCE!
        assert call_counts["generate"] == 1
        # In-flight map should now be cleaned up after a small delay
        await asyncio.sleep(0.02)
        assert "repo_pr1" not in in_flight

    asyncio.run(runner())

def test_memory_release_and_cleanup():
    from generator import release_process_memory
    from github import GitHubClient
    import time

    # 1. release_process_memory runs cleanly
    release_process_memory()

    # 2. GitHubClient cache pruning
    client = GitHubClient(token="mock", cache_ttl=0.01)
    client._pr_info_cache[("owner", "repo", 1)] = (time.time() - 1.0, {"data": 123})
    client._pr_files_cache[("owner", "repo", 1)] = (time.time() - 1.0, ["file1"])
    client._prune_expired_cache(time.time())
    assert ("owner", "repo", 1) not in client._pr_info_cache
    assert ("owner", "repo", 1) not in client._pr_files_cache

def pytest_raises(exception_cls):
    class ContextManager:
        def __enter__(self):
            return self
        def __exit__(self, exc_type, exc_val, exc_tb):
            if exc_type is None or not issubclass(exc_type, exception_cls):
                raise AssertionError(f"Expected {exception_cls.__name__} but got {exc_type}")
            return True
    return ContextManager()


