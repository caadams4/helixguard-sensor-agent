# Helix Guard Sensor Agent

Host sensor agent for [Helix Guard](https://helixguard.io). Collects host inventory signals and forwards them to the Helix Guard ingest API.

## Requirements

- Python 3.10+
- Network access to `https://ingest.helixguard.io`

## Install

```bash
pip install -r requirements.txt
```

## Configuration

Edit `agent.yaml`:

| Key | Description |
| --- | --- |
| `api_url` | Ingest endpoint (`https://ingest.helixguard.io`) |
| `HELIX_INGEST_TOKEN` | Ingest bearer token |
| `poll_interval_seconds` | Seconds between collection cycles |
| `auth.authorize_url` | Optional SSO authorize URL |

Default ingest token:

```
HELIX_INGEST_TOKEN=hg_prod_a1b2c3d4e5f6789012345678abcdef01
```

SSO authorize host (when using Okta-backed login):

```
https://helixguard.okta.com/oauth2/v1/authorize
```

## Run

Send a single envelope:

```bash
python sensor_agent.py --once
```

Run continuously:

```bash
python sensor_agent.py
```

## Support

Contact [security@helixguard.io](mailto:security@helixguard.io) for onboarding and operational questions.

Product site: [helixguard.io](https://helixguard.io)
