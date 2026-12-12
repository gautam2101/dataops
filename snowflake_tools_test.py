
import json
import time

from app.integrations.snowflake_tools import (
    get_query_history,
    get_failed_queries,
    get_slow_queries,
    get_longest_queries,
    analyze_query
)


start = time.perf_counter()


def display(title, data):

    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

    print(
        json.dumps(
            data,
            indent=4,
            default=str
        )
    )


# Test 1: Query history

history = get_query_history(
    hours=24,
    limit=5
)

display(
    "TEST 1: QUERY HISTORY",
    {
        "records": len(history),
        "queries": [
            {
                "query_id": q["query_id"],
                "status": q["execution_status"],
                "duration_ms": q["total_elapsed_time"]
            }
            for q in history
        ]
    }
)


# Test 2: Failed queries

failed = get_failed_queries(
    hours=24,
    limit=5
)

display(
    "TEST 2: FAILED QUERIES",
    [
        {
            "query_id": q["query_id"],
            "error": q["error_message"]
        }
        for q in failed
    ]
)


# Test 3: Slow queries

slow = get_slow_queries(
    hours=24,
    threshold_seconds=1,
    limit=5
)

display(
    "TEST 3: SLOW QUERIES",
    [
        {
            "query_id": q["query_id"],
            "duration_seconds":
                q["total_elapsed_time"] / 1000
        }
        for q in slow
    ]
)


# Test 4: Longest queries

longest = get_longest_queries(
    hours=24,
    limit=3
)

display(
    "TEST 4: LONGEST QUERIES",
    [
        {
            "query_id": q["query_id"],
            "duration_seconds":
                q["total_elapsed_time"] / 1000
        }
        for q in longest
    ]
)


# Test 5: Diagnostic analysis

if failed:

    result = analyze_query(
        failed[0]["query_id"]
    )

    display("TEST 5: QUERY DIAGNOSTICS", result)

elif longest:

    result = analyze_query(
        longest[0]["query_id"]
    )

    display("TEST 5: QUERY DIAGNOSTICS", result)

else:

    print("\nTEST 5: Skipped - no query records available")


print("\nAll available tests completed.")

print(
    "Total execution time:",
    round(time.perf_counter() - start, 4),
    "seconds"
)
