from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import os
import asyncio
import logging
from github import GitHubClient
from generator import CatalogGenerator, CatalogGenerationError

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

__version__ = "0.2.1"  # x-release-please-version

app = FastAPI(title="Catalog Generator Service", version=__version__)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
CACHE_DIR = os.getenv("CATALOG_CACHE_DIR", "/tmp/catalog_cache")

github_client = GitHubClient(token=GITHUB_TOKEN)
generator = CatalogGenerator(cache_dir=CACHE_DIR)

# Single-flight build coordination to avoid redundant builds and AnyIO thread exhaustion
_in_flight_builds: dict[tuple, asyncio.Task] = {}
_in_flight_lock = asyncio.Lock()


@app.on_event("startup")
async def startup_event():
    if GITHUB_TOKEN:
        # Sanitize token for logging: show prefix, length, and last 4 chars
        token_preview = (
            f"{GITHUB_TOKEN[:10]}...{GITHUB_TOKEN[-4:]}"
            if len(GITHUB_TOKEN) > 15
            else "***"
        )
        logger.info(
            f"Service started with GITHUB_TOKEN: {token_preview} (length: {len(GITHUB_TOKEN)})"
        )
    else:
        logger.warning(
            "Service started WITHOUT GITHUB_TOKEN. GitHub API rate limits will be low."
        )

    repo_secrets = os.getenv("REPO_SECRETS_JSON")
    if repo_secrets:
        logger.info(f"REPO_SECRETS_JSON is configured (length: {len(repo_secrets)})")


def get_memory_info() -> dict:
    """Reads current process RSS and virtual memory from /proc/self/status on Linux."""
    try:
        with open("/proc/self/status") as f:
            lines = f.readlines()
        res = {}
        for line in lines:
            if line.startswith("VmRSS:"):
                res["rss_mb"] = round(int(line.split()[1]) / 1024, 2)
            elif line.startswith("VmSize:"):
                res["vms_mb"] = round(int(line.split()[1]) / 1024, 2)
        return res
    except Exception:
        return {}


@app.get("/health")
@app.get("/healthz")
async def health_check():
    """Health check endpoint that always responds immediately and reports memory statistics."""
    return {
        "status": "ok",
        "version": __version__,
        "memory": get_memory_info(),
    }


@app.get("/{owner}/{repo}/pull/{number}/{path:path}")
async def get_catalog_file(
    owner: str,
    repo: str,
    number: int,
    path: str,
    request: Request,
    refresh: bool = False,
):
    """
    Dynamically generates and serves STAC catalog files for a specific GitHub Pull Request.
    Add `?refresh=true` to force re-generation of the catalog.
    """
    # Determine the service base URL for this PR to ensure STAC links are correct
    base_url = str(request.base_url)
    if not base_url.endswith("/"):
        base_url += "/"
    service_pr_url = f"{base_url}{owner}/{repo}/pull/{number}/"

    logger.info(
        f"Request for {path} in {owner}/{repo} PR #{number} (refresh={refresh})"
    )

    try:
        # 1. Fetch PR information from GitHub (cached with TTL)
        pr_info = await asyncio.to_thread(
            github_client.get_pr_info, owner, repo, number, force_refresh=refresh
        )
        head_info = github_client.get_head_info(pr_info)
        sha = head_info["sha"]
        clone_url = head_info["clone_url"]

        # Fetch modified files in the PR (cached with TTL)
        pr_files = await asyncio.to_thread(
            github_client.get_pr_files, owner, repo, number, force_refresh=refresh
        )

        logger.info(f"PR #{number} changed {len(pr_files)} files: {pr_files}")

        # 2. Single-flight generation: reuse in-progress generation for the same PR
        build_key = (owner, repo, number)
        async with _in_flight_lock:
            if build_key in _in_flight_builds and not refresh:
                task = _in_flight_builds[build_key]
            else:
                task = asyncio.create_task(
                    asyncio.to_thread(
                        generator.generate,
                        clone_url=clone_url,
                        owner=owner,
                        repo=repo,
                        sha=sha,
                        pull_number=number,
                        service_base_url=service_pr_url,
                        pr_files=pr_files,
                        force_refresh=refresh,
                    )
                )
                _in_flight_builds[build_key] = task

                def _cleanup(completed_task, k=build_key):
                    async def _remove():
                        async with _in_flight_lock:
                            if _in_flight_builds.get(k) is completed_task:
                                _in_flight_builds.pop(k, None)
                    asyncio.create_task(_remove())

                task.add_done_callback(_cleanup)

        # Await completion of generation task
        build_dir = await asyncio.shield(task)

        # eodash_catalog often outputs into a subdirectory named after the catalog ID.
        if os.path.exists(build_dir):
            items = os.listdir(build_dir)
            if len(items) == 1:
                single_item_path = os.path.join(build_dir, items[0])
                if os.path.isdir(single_item_path):
                    build_dir = single_item_path

        # 3. Serve the requested file
        file_path = os.path.join(build_dir, path)

        # Special case: if catalog.json is requested but not found,
        # look for any .json file in the build root.
        if path == "catalog.json" and not os.path.exists(file_path):
            json_files = [
                f
                for f in os.listdir(build_dir)
                if f.endswith(".json") and os.path.isfile(os.path.join(build_dir, f))
            ]
            if json_files:
                file_path = os.path.join(build_dir, json_files[0])
                logger.info(f"catalog.json not found, falling back to {json_files[0]}")

        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            raise HTTPException(
                status_code=404, detail=f"File {path} not found in generated catalog"
            )

        # Set the correct MIME type for Parquet files
        if file_path.endswith(".parquet"):
            return FileResponse(file_path, media_type="application/vnd.apache.parquet")

        return FileResponse(file_path)

    except CatalogGenerationError as e:
        status_code = 504 if e.is_timeout else 422
        logger.error(f"Catalog generation subprocess failed: {e}")
        # Parse the stderr to make it more readable in the JSON response
        stderr_lines = [line for line in e.stderr.strip().split("\n") if line]
        error_summary = (
            stderr_lines[-1]
            if stderr_lines
            else str(e)
        )

        raise HTTPException(
            status_code=status_code,
            detail={
                "message": "Catalog generation timed out." if e.is_timeout else "Catalog configuration or generation error.",
                "error_summary": error_summary,
                "traceback": stderr_lines,
            },
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Error processing request")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/")
async def read_root():
    return {
        "message": "Catalog Generator Service is running.",
        "usage": "/{owner}/{repo}/pull/{number}/catalog.json",
        "example": "/GTIF-Austria/public-catalog/pull/135/catalog.json",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
