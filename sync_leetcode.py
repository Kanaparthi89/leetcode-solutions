
#!/usr/bin/env python3

import json
import os
import re
import sys
import time
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


URL = "https://leetcode.com/graphql/"
STATE_FILE = Path(".leetcode_synced.json")
SUBMISSION_LIMIT = 20

LANG_EXTENSION = {
    "python3": "py",
    "python": "py",
    "java": "java",
    "cpp": "cpp",
    "c++": "cpp",
    "c": "c",
    "csharp": "cs",
    "c#": "cs",
    "javascript": "js",
    "typescript": "ts",
    "kotlin": "kt",
    "swift": "swift",
    "golang": "go",
    "go": "go",
    "ruby": "rb",
    "rust": "rs",
    "php": "php",
    "mysql": "sql",
    "mssql": "sql",
    "oraclesql": "sql",
    "postgresql": "sql",
    "bash": "sh",
    "shell": "sh",
    "scala": "scala",
    "dart": "dart",
    "elixir": "ex",
    "erlang": "erl",
    "racket": "rkt",
}


class SyncError(Exception):
    pass


class AuthenticationError(SyncError):
    pass


def create_client():
    required = [
        "LEETCODE_USERNAME",
        "LEETCODE_SESSION",
        "LEETCODE_CSRF_TOKEN",
    ]

    missing = [key for key in required if not os.getenv(key)]

    if missing:
        raise AuthenticationError(
            "Missing GitHub secrets: " + ", ".join(missing)
        )

    csrf = os.environ["LEETCODE_CSRF_TOKEN"].strip()

    client = requests.Session()

    client.cookies.update({
        "LEETCODE_SESSION": os.environ["LEETCODE_SESSION"].strip(),
        "csrftoken": csrf,
    })

    client.headers.update({
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Referer": "https://leetcode.com/",
        "Origin": "https://leetcode.com",
        "X-CSRFToken": csrf,
        "User-Agent": "LeetCodeSolutionsSync/1.0",
    })

    retry = Retry(
        total=3,
        connect=3,
        read=3,
        status=3,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["POST"],
        respect_retry_after_header=True,
        raise_on_status=False,
    )

    client.mount(
        "https://",
        HTTPAdapter(max_retries=retry),
    )

    return client


def gql(client, query, variables=None):
    try:
        response = client.post(
            URL,
            json={
                "query": query,
                "variables": variables or {},
            },
            timeout=(10, 30),
        )
    except requests.RequestException as exc:
        raise SyncError(
            f"Network request failed: {type(exc).__name__}"
        ) from None

    if response.status_code in (401, 403):
        raise AuthenticationError(
            f"LeetCode returned HTTP {response.status_code}. "
            "Check session credentials or access restrictions."
        )

    if response.status_code != 200:
        raise SyncError(
            f"LeetCode returned HTTP {response.status_code}"
        )

    try:
        payload = response.json()
    except ValueError:
        raise SyncError(
            "LeetCode returned a non-JSON response."
        ) from None

    if payload.get("errors"):
        messages = " ".join(
            str(error.get("message", ""))
            for error in payload["errors"]
        ).lower()

        if any(word in messages for word in (
            "unauthenticated",
            "not authenticated",
            "not logged",
            "unauthorized",
            "permission denied",
        )):
            raise AuthenticationError(
                "LeetCode rejected authenticated access."
            )

        raise SyncError(
            "LeetCode returned a GraphQL error. "
            "The API schema or access requirements may have changed."
        )

    data = payload.get("data")

    if not isinstance(data, dict):
        raise SyncError("LeetCode returned missing or invalid data.")

    return data


def validate_session(client, username):
    query = """
    query {
        userStatus {
            isSignedIn
            username
        }
    }
    """

    status = gql(client, query).get("userStatus") or {}

    if not status.get("isSignedIn"):
        raise AuthenticationError(
            "LeetCode session is not authenticated. "
            "Refresh LEETCODE_SESSION and LEETCODE_CSRF_TOKEN."
        )

    actual_username = status.get("username")

    if not actual_username:
        raise AuthenticationError(
            "Authenticated username could not be verified."
        )

    if actual_username.lower() != username.lower():
        raise AuthenticationError(
            "Authenticated account does not match LEETCODE_USERNAME."
        )

    print("LeetCode authentication verified.")


def recent_submissions(client, username):
    query = """
    query($username: String!, $limit: Int!) {
        recentAcSubmissionList(
            username: $username,
            limit: $limit
        ) {
            id
            titleSlug
        }
    }
    """

    data = gql(client, query, {
        "username": username,
        "limit": SUBMISSION_LIMIT,
    })

    submissions = data.get("recentAcSubmissionList")

    if not isinstance(submissions, list):
        raise SyncError("Invalid recent submissions response.")

    return submissions


def question_data(client, slug):
    query = """
    query($slug: String!) {
        question(titleSlug: $slug) {
            questionFrontendId
            title
            difficulty
            topicTags {
                name
            }
        }
    }
    """

    return gql(
        client,
        query,
        {"slug": slug},
    ).get("question")


def submission_data(client, submission_id):
    query = """
    query($id: Int!) {
        submissionDetails(submissionId: $id) {
            code
            lang {
                name
            }
        }
    }
    """

    details = gql(
        client,
        query,
        {"id": int(submission_id)},
    ).get("submissionDetails")

    if not isinstance(details, dict):
        raise SyncError(
            "Submission details unavailable. "
            "Check authentication or API compatibility."
        )

    code = details.get("code")
    language = (details.get("lang") or {}).get("name")

    if not isinstance(code, str) or not code.strip():
        raise SyncError("Submission code is missing.")

    if not language:
        raise SyncError("Submission language is missing.")

    return code, language


def slugify(text):
    return re.sub(
        r"[^a-z0-9]+",
        "-",
        text.lower(),
    ).strip("-")


def load_state():
    if not STATE_FILE.exists():
        return set()

    try:
        data = json.loads(
            STATE_FILE.read_text(encoding="utf-8")
        )

        if not isinstance(data, list):
            raise ValueError("Invalid state format")

        return {str(item) for item in data}

    except (ValueError, OSError):
        raise SyncError(
            "Existing sync state is invalid. "
            "Stopping to protect historical submissions."
        ) from None


def atomic_write(path, content):
    temporary = path.with_name(path.name + ".tmp")

    temporary.write_text(
        content,
        encoding="utf-8",
    )

    temporary.replace(path)


def save_state(synced):
    atomic_write(
        STATE_FILE,
        json.dumps(
            sorted(synced, key=str),
            indent=2,
        ) + "\n",
    )


def save_solution(sub, question, code, language):
    slug = sub["titleSlug"]
    submission_id = str(sub["id"])

    if not re.fullmatch(r"[a-z0-9-]+", slug):
        raise SyncError("Invalid problem slug.")

    if not submission_id.isdigit():
        raise SyncError("Invalid submission ID.")

    extension = LANG_EXTENSION.get(
        language.lower(),
        "txt",
    )

    tags = question.get("topicTags") or []

    topic = (
        slugify(tags[0]["name"])
        if tags else "uncategorized"
    ) or "uncategorized"

    problem_id = str(
        question["questionFrontendId"]
    ).zfill(4)

    if not re.fullmatch(r"[a-zA-Z0-9_-]+", problem_id):
        raise SyncError("Invalid problem ID.")

    folder_name = f"{problem_id}-{slug}"

    # Reuse existing folders if LeetCode changes topic ordering.
    existing = sorted(Path(".").glob(f"*/{folder_name}"))

    folder = (
        existing[0]
        if existing
        else Path(topic) / folder_name
    )

    folder.mkdir(parents=True, exist_ok=True)

    solution = folder / f"solution.{extension}"

    # Preserve an existing solution instead of overwriting it.
    if solution.exists():
        previous_code = solution.read_text(encoding="utf-8")

        if previous_code.strip() != code.strip():
            solution = folder / (
                f"solution-{submission_id}.{extension}"
            )

    atomic_write(solution, code.rstrip() + "\n")

    tag_names = ", ".join(
        tag["name"] for tag in tags
    ) or "None"

    readme = f"""# {problem_id}. {question["title"]}

**Difficulty:** {question["difficulty"]}

**Tags:** {tag_names}

**Link:** https://leetcode.com/problems/{slug}/
"""

    if not (folder / "README.md").exists():
        atomic_write(folder / "README.md", readme)

    print(f"Synced: {solution}")


def write_summary(discovered, synced, existing, failed):
    summary = f"""## LeetCode Sync Report

| Metric | Count |
|---|---:|
| Discovered submissions | {discovered} |
| Newly synchronized | {synced} |
| Already synchronized | {existing} |
| Failed submissions | {failed} |
"""

    print(summary)

    summary_path = os.getenv("GITHUB_STEP_SUMMARY")

    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as file:
            file.write(summary)


def main():
    discovered = 0
    count = 0
    existing = 0
    failed = 0

    try:
        with create_client() as client:
            username = os.environ["LEETCODE_USERNAME"].strip()

            validate_session(client, username)

            synced = load_state()

            submissions = recent_submissions(
                client,
                username,
            )

            discovered = len(submissions)

            print(f"Discovered {discovered} submissions.")

            for sub in reversed(submissions):
                sub_id = str(sub["id"])
                slug = sub["titleSlug"]

                if sub_id in synced:
                    existing += 1
                    continue

                try:
                    question = question_data(client, slug)

                    if not question:
                        raise SyncError("Question metadata missing.")

                    code, language = submission_data(
                        client,
                        sub_id,
                    )

                    save_solution(
                        sub,
                        question,
                        code,
                        language,
                    )

                    synced.add(sub_id)
                    save_state(synced)

                    count += 1

                except AuthenticationError:
                    failed += 1
                    raise

                except SyncError as exc:
                    failed += 1
                    print(f"Failed: {slug}: {exc}")

                time.sleep(1)

    except SyncError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)

        write_summary(
            discovered, count, existing, failed
        )

        return 1

    write_summary(
        discovered, count, existing, failed
    )

    if failed:
        print("Sync incomplete. Review failed submissions.")
        return 1

    print(f"Done. {count} new solution(s) synced.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
