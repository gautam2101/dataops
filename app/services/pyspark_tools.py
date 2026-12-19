from statistics import median
from urllib.parse import quote

from app.services.pyspark_connection import get_spark_data


def application_path(app_id, attempt_id=None):

    path = (
        "/api/v1/applications/"
        + quote(str(app_id), safe="")
    )

    if attempt_id is not None:
        path += "/" + quote(str(attempt_id), safe="")

    return path


def list_applications(limit=50):

    return get_spark_data(
        "/api/v1/applications",
        params={"limit": limit}
    )


def get_application(app_id, attempt_id=None):

    return get_spark_data(
        application_path(app_id, attempt_id)
    )


def get_jobs(app_id, attempt_id=None):

    return get_spark_data(
        application_path(app_id, attempt_id) + "/jobs"
    )


def get_stages(app_id, attempt_id=None):

    return get_spark_data(
        application_path(app_id, attempt_id) + "/stages"
    )


def get_executors(app_id, attempt_id=None):

    return get_spark_data(
        application_path(app_id, attempt_id) + "/allexecutors"
    )


def get_stage_tasks(
    app_id,
    stage_id,
    stage_attempt_id=0,
    attempt_id=None,
    offset=0,
    length=1000
):

    endpoint = (
        application_path(app_id, attempt_id)
        + f"/stages/{int(stage_id)}"
        + f"/{int(stage_attempt_id)}/taskList"
    )

    return get_spark_data(
        endpoint,
        params={
            "offset": offset,
            "length": length
        }
    )


def get_failed_jobs(app_id, attempt_id=None):

    return [
        job
        for job in get_jobs(app_id, attempt_id)
        if job.get("status") == "FAILED"
    ]


def get_failed_stages(app_id, attempt_id=None):

    return [
        stage
        for stage in get_stages(app_id, attempt_id)
        if stage.get("status") == "FAILED"
    ]


def get_slow_applications(
    threshold_seconds=15,
    limit=50
):

    slow_apps = []

    for app in list_applications(limit):

        for attempt in app.get("attempts", []):

            if not attempt.get("completed"):
                continue

            duration_ms = attempt.get("duration", 0)

            if duration_ms < 0:
                continue

            duration = duration_ms / 1000

            if duration >= threshold_seconds:

                slow_apps.append({
                    "app_id": app["id"],
                    "name": app["name"],
                    "attempt_id": attempt.get("attemptId"),
                    "duration_seconds": round(duration, 2)
                })

    return sorted(
        slow_apps,
        key=lambda app: app["duration_seconds"],
        reverse=True
    )


def get_shuffle_metrics(app_id, attempt_id=None):

    results = []

    for stage in get_stages(app_id, attempt_id):

        results.append({
            "stage_id": stage.get("stageId"),
            "attempt_id": stage.get("attemptId"),
            "status": stage.get("status"),
            "shuffle_read_bytes": stage.get(
                "shuffleReadBytes", 0
            ),
            "shuffle_write_bytes": stage.get(
                "shuffleWriteBytes", 0
            ),
            "memory_spill_bytes": stage.get(
                "memoryBytesSpilled", 0
            ),
            "disk_spill_bytes": stage.get(
                "diskBytesSpilled", 0
            )
        })

    return sorted(
        results,
        key=lambda stage: (
            stage["shuffle_read_bytes"]
            + stage["shuffle_write_bytes"]
        ),
        reverse=True
    )


def get_skew_metrics(app_id, attempt_id=None):

    results = []

    for stage in get_stages(app_id, attempt_id):

        if stage.get("status") != "COMPLETE":
            continue

        stage_id = stage["stageId"]
        stage_attempt_id = stage.get("attemptId", 0)

        tasks = get_stage_tasks(
            app_id,
            stage_id,
            stage_attempt_id,
            attempt_id
        )

        durations = []
        shuffle_reads = []

        for task in tasks:

            if task.get("status") != "SUCCESS":
                continue

            duration = task.get("duration")

            if duration is not None and duration >= 0:
                durations.append(duration)

            metrics = task.get("taskMetrics") or {}

            shuffle = metrics.get(
                "shuffleReadMetrics"
            ) or {}

            shuffle_reads.append(
                shuffle.get("remoteBytesRead", 0)
                + shuffle.get("localBytesRead", 0)
            )

        if len(durations) < 3:
            continue

        median_duration = median(durations)
        max_duration = max(durations)

        duration_ratio = (
            max_duration / median_duration
            if median_duration > 0 else None
        )

        median_shuffle = (
            median(shuffle_reads)
            if shuffle_reads else 0
        )

        max_shuffle = max(shuffle_reads, default=0)

        shuffle_ratio = (
            max_shuffle / median_shuffle
            if median_shuffle > 0 else None
        )

        suspected_skew = (
            duration_ratio is not None
            and duration_ratio >= 3
            and shuffle_ratio is not None
            and shuffle_ratio >= 3
        )

        results.append({
            "stage_id": stage_id,
            "stage_attempt_id": stage_attempt_id,
            "tasks_analyzed": len(durations),
            "median_task_ms": median_duration,
            "max_task_ms": max_duration,
            "duration_ratio": (
                round(duration_ratio, 2)
                if duration_ratio is not None else None
            ),
            "shuffle_ratio": (
                round(shuffle_ratio, 2)
                if shuffle_ratio is not None else None
            ),
            "max_shuffle_read_bytes": max_shuffle,
            "suspected_skew": suspected_skew
        })

    return results