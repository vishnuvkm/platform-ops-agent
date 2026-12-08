"""Unit tests for the read-only AWS tools. All AWS calls are mocked with moto."""
import boto3
import pytest
from moto import mock_aws

from ops_agent.tools import list_alarms, list_instances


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
