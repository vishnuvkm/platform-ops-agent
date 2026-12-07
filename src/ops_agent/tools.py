"""Read-only AWS tools for the ops agent."""


def list_alarms(cloudwatch) -> list[dict]:
    """Return the CloudWatch metric alarms that are currently in the ALARM state.

    Takes a boto3 CloudWatch client so tests can pass a mocked one.
    Composite alarms are not included yet.
    """
    # describe_alarms returns results in pages; the paginator reads all of them.
    paginator = cloudwatch.get_paginator("describe_alarms")
    return [
        {
            "name": alarm["AlarmName"],
            "state": alarm["StateValue"],
            "reason": alarm.get("StateReason", ""),
            "since": alarm["StateUpdatedTimestamp"].isoformat(),
        }
        for page in paginator.paginate(StateValue="ALARM")
        for alarm in page["MetricAlarms"]
    ]
