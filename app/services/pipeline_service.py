# import re

# from app.database.queries import get_all_pipeline_names


# def identify_pipeline(question: str):

#     pipeline_names = get_all_pipeline_names()

#     for pipeline_name in pipeline_names:

#         pattern = r"\b" + re.escape(pipeline_name) + r"\b"

#         if re.search(pattern, question, re.IGNORECASE):
#             return pipeline_name

#     return None

# output is  customer_etl

import re

from app.database.queries import (
    get_all_pipeline_names,
    get_pipeline_by_name,
    get_incidents_by_pipeline
)


# 1. Identify pipeline from user question
def identify_pipeline(question: str):

    pipeline_names = get_all_pipeline_names()

    for pipeline_name in pipeline_names:

        pattern = r"\b" + re.escape(pipeline_name) + r"\b"

        if re.search(pattern, question, re.IGNORECASE):
            return pipeline_name

    return None


# 2. Retrieve pipeline context
def get_pipeline_context(pipeline_name: str):

    pipeline_details = get_pipeline_by_name(pipeline_name)

    if pipeline_details is None:
        return None

    historical_incidents = get_incidents_by_pipeline(
        pipeline_name
    )

    return {
        "pipeline_name": pipeline_name,
        "pipeline_details": pipeline_details,
        "historical_incidents": historical_incidents
    }