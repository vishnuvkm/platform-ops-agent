"""Read-only AWS tools for the ops agent."""

from datetime import datetime, timedelta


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


def list_buckets(s3) -> list[dict]:
    """Return the name of every S3 bucket in the account."""
    return [{"name": bucket["Name"]} for bucket in s3.list_buckets()["Buckets"]]


def cost_by_service(cost_explorer, month: str) -> list[dict]:
    """Return the cost of each AWS service for one month (YYYY-MM), most expensive first.

    Each call to the real Cost Explorer API is billed (about 0.01 USD per page).
    """
    # strptime raises ValueError for anything that is not YYYY-MM.
    start = datetime.strptime(month, "%Y-%m")
    # The end date is exclusive: day 1 of the following month.
    end = (start + timedelta(days=32)).replace(day=1)
    request = {
        "TimePeriod": {"Start": f"{start:%Y-%m-%d}", "End": f"{end:%Y-%m-%d}"},
        "Granularity": "MONTHLY",
        "Metrics": ["UnblendedCost"],
        "GroupBy": [{"Type": "DIMENSION", "Key": "SERVICE"}],
    }

    rows = []
    while True:
        response = cost_explorer.get_cost_and_usage(**request)
        for period in response["ResultsByTime"]:
            for group in period["Groups"]:
                cost = group["Metrics"]["UnblendedCost"]
                rows.append(
                    {
                        "service": group["Keys"][0],
                        "amount": round(float(cost["Amount"]), 2),
                        "currency": cost["Unit"],
                    }
                )
        if "NextPageToken" not in response:
            break
        request["NextPageToken"] = response["NextPageToken"]

    return sorted(rows, key=lambda row: row["amount"], reverse=True)
