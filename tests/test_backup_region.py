"""The S3 region for CNPG backups comes from a key in the backup credentials Secret
(postgres.backup.credentialsSecret.regionKey), because the barman-cloud plugin reads
s3Credentials.region only as a Secret key reference. Unset, nothing changes.

Run: python -m pytest tests/  (needs helm, PyYAML and pytest)
"""
from test_device_access import find, render

WITH_ESO = [
    "--set", "externalSecrets.secretStore.enabled=true",
    "--set", "externalSecrets.backupCredentials.enabled=true",
]
REGION = ["--set", "postgres.backup.credentialsSecret.regionKey=REGION"]


def s3_credentials(docs):
    return find(docs, "ObjectStore", "minio-store")["spec"]["configuration"]["s3Credentials"]


def eso_keys(docs):
    return [e["secretKey"] for e in find(docs, "ExternalSecret", "minio")["spec"]["data"]]


def test_no_region_by_default():
    docs = render(*WITH_ESO)
    assert "region" not in s3_credentials(docs)
    assert eso_keys(docs) == ["ACCESS_KEY_ID", "ACCESS_SECRET_KEY"]


def test_region_key_is_read_from_the_credentials_secret():
    docs = render(*REGION)
    assert s3_credentials(docs)["region"] == {"name": "minio", "key": "REGION"}


def test_external_secret_syncs_the_region_property():
    docs = render(*WITH_ESO, *REGION)
    assert eso_keys(docs) == ["ACCESS_KEY_ID", "ACCESS_SECRET_KEY", "REGION"]
    region = find(docs, "ExternalSecret", "minio")["spec"]["data"][2]["remoteRef"]
    assert region == {"key": "kv/polaris", "property": "REGION"}
