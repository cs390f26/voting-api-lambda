"""Return one fixed poll for GET /polls/{pollId}."""

import json


HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Content-Type": "application/json",
}

POLLS = {
    "k7m2xq9p": {
        "id": "k7m2xq9p",
        "question": "Favorite lunch spot on campus?",
        "options": [
            {"number": 1, "text": "Commons"},
            {"number": 2, "text": "HUB"},
            {"number": 3, "text": "Off campus"},
            {"number": 4, "text": "Skip lunch"},
        ],
        "totalVotes": 43,
    },
    "n4w8rt3c": {
        "id": "n4w8rt3c",
        "question": "Should the library extend weekend hours?",
        "options": [
            {"number": 1, "text": "Yes"},
            {"number": 2, "text": "No"},
        ],
        "totalVotes": 23,
    },
}


def lambda_handler(event, context):
    poll_id = event["pathParameters"]["pollId"]
    poll = POLLS.get(poll_id)
    if poll is None:
        body = {
            "error": {
                "code": "POLL_NOT_FOUND",
                "message": "Poll not found",
            }
        }
        return {"statusCode": 404, "headers": HEADERS, "body": json.dumps(body)}
    return {"statusCode": 200, "headers": HEADERS, "body": json.dumps(poll)}
