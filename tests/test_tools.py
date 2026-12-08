"""Unit tests for the read-only AWS tools. All AWS calls are mocked with moto."""
import boto3
import pytest
from botocore.stub import Stubber
from moto import mock_aws

from ops_agent.tools import cost_by_service, list_alarms, list_buckets, list_instances


@pytest.fixture(autouse=True)
def fake_aws_credentials(monkeypatch):
    # Fake credentials so boto3 never looks for (or uses) real ones.
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")


@pytest.fixture
def cloudwatch():
    with mock_aws():
        yield boto3.client("cloudwatch", region_name="us-east-1")


def _create_alarm(client, name):
    client.put_metric_alarm(
        AlarmName=name,
        MetricName="CPUUtilization",
        Namespace="AWS/EC2",
        Statistic="Average",
        Period=60,
        EvaluationPeriods=1,
        Threshold=80.0,
        ComparisonOperator="GreaterThanThreshold",
    )


def test_list_alarms_returns_only_alarms_in_alarm_state(cloudwatch):
    _create_alarm(cloudwatch, "HighCPU-web-1")
    _create_alarm(cloudwatch, "HighCPU-web-2")
    cloudwatch.set_alarm_state(
        AlarmName="HighCPU-web-1", StateValue="ALARM", StateReason="test"
    )
    cloudwatch.set_alarm_state(
        AlarmName="HighCPU-web-2", StateValue="OK", StateReason="test"
    )

    result = list_alarms(cloudwatch)

    assert [a["name"] for a in result] == ["HighCPU-web-1"]
    assert result[0]["state"] == "ALARM"


def test_list_alarms_returns_empty_list_when_nothing_is_alarming(cloudwatch):
    assert list_alarms(cloudwatch) == []


@pytest.fixture
def ec2():
    with mock_aws():
        yield boto3.client("ec2", region_name="us-east-1")


def test_list_instances_returns_id_type_and_state(ec2):
    created = ec2.run_instances(
        ImageId="ami-12345678", InstanceType="t3.micro", MinCount=1, MaxCount=1
    )
    instance_id = created["Instances"][0]["InstanceId"]

    result = list_instances(ec2)

    assert result[0]["id"] == instance_id
    assert result[0]["type"] == "t3.micro"
    assert result[0]["state"] == "running"


@pytest.fixture
def s3():
    with mock_aws():
        yield boto3.client("s3", region_name="us-east-1")


def test_list_buckets_returns_names(s3):
    s3.create_bucket(Bucket="logs-bucket")

    result = list_buckets(s3)

    assert result == [{"name": "logs-bucket"}]


@pytest.fixture
def cost_explorer():
    # Stubber replays canned responses and fails on any unexpected request.
    client = boto3.client("ce", region_name="us-east-1")
    with Stubber(client) as stubber:
        yield client, stubber
        stubber.assert_no_pending_responses()


def _cost_request(start, end, **extra):
    return {
        "TimePeriod": {"Start": start, "End": end},
        "Granularity": "MONTHLY",
        "Metrics": ["UnblendedCost"],
        "GroupBy": [{"Type": "DIMENSION", "Key": "SERVICE"}],
        **extra,
    }


def _cost_response(costs, next_token=None):
    groups = [
        {"Keys": [name], "Metrics": {"UnblendedCost": {"Amount": amount, "Unit": "USD"}}}
        for name, amount in costs
    ]
    response = {"ResultsByTime": [{"Groups": groups}]}
    if next_token:
        response["NextPageToken"] = next_token
    return response


def test_cost_by_service_returns_numbers_most_expensive_first(cost_explorer):
    client, stubber = cost_explorer
    stubber.add_response(
        "get_cost_and_usage",
        _cost_response([("Amazon S3", "3.2049"), ("Amazon EC2", "42.1")]),
        _cost_request("2026-11-01", "2026-12-01"),
    )

    result = cost_by_service(client, "2026-11")

    assert result == [
        {"service": "Amazon EC2", "amount": 42.1, "currency": "USD"},
        {"service": "Amazon S3", "amount": 3.2, "currency": "USD"},
    ]


def test_cost_by_service_handles_december_and_multiple_pages(cost_explorer):
    client, stubber = cost_explorer
    stubber.add_response(
        "get_cost_and_usage",
        _cost_response([("Amazon S3", "1.0")], next_token="page-2"),
        _cost_request("2025-12-01", "2026-01-01"),
    )
    stubber.add_response(
        "get_cost_and_usage",
        _cost_response([("Amazon EC2", "2.0")]),
        _cost_request("2025-12-01", "2026-01-01", NextPageToken="page-2"),
    )

    result = cost_by_service(client, "2025-12")

    assert [row["service"] for row in result] == ["Amazon EC2", "Amazon S3"]


def test_cost_by_service_rejects_a_badly_formed_month(cost_explorer):
    client, _ = cost_explorer
    with pytest.raises(ValueError):
        cost_by_service(client, "last month")
