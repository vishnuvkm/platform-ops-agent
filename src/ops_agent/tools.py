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


def list_instances(ec2) -> list[dict]:
    """Return the ID, type and state of every EC2 instance in the client's region."""
    paginator = ec2.get_paginator("describe_instances")
    return [
        {
            "id": instance["InstanceId"],
            "type": instance["InstanceType"],
            "state": instance["State"]["Name"],
        }
        for page in paginator.paginate()
        for reservation in page["Reservations"]
        for instance in reservation["Instances"]
    ]