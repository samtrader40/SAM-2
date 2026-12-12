"""PostgreSQL operational readiness integration: safe health snapshots and alert recovery."""
import hashlib
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

import psycopg

from sam_runtime.database import sync_operational_alert_state
from sam_runtime.health import (build_operational_alerts, collect_health,
                                collect_metrics_health_from_environment)
from sam_runtime.metrics import render_prometheus


class OperationalReadinessIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dsn = os.environ["SAM_DATABASE_URL"]
        cls.metrics_dsn = os.environ["SAM_METRICS_DATABASE_URL"]

    def test_health_snapshot_and_durable_alert_lifecycle(self):
        snapshot = collect_health(self.dsn)
        self.assertIn(snapshot["status"], {"ok", "degraded"})
        self.assertEqual(
            set(snapshot),
            {"generated_at", "status", "degradation_reasons", "queue",
             "degraded_active_endpoints", "security_failures_24h", "failure_classes_24h", "backup", "backup_storage"},
        )
        rendered = json.dumps(snapshot, ensure_ascii=False)
        self.assertNotIn(self.dsn, rendered)
        self.assertNotIn(self.metrics_dsn, rendered)
        self.assertNotIn("endpoint_url", rendered)
        self.assertNotIn("password", rendered)

        key = f"stage42_{uuid4().hex}"
        warning = {
            "key": key,
            "severity": "warning",
            "payload": {
                "status": "degraded", "expired_leases": 1,
                "oldest_queued_age_seconds": 720,
                "degraded_active_endpoints": 0, "security_failures_24h": 0,
            },
        }
        self.assertEqual(sync_operational_alert_state(self.dsn, [warning]), 1)
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT status,severity,occurrence_count FROM operational_alerts WHERE alert_key=%s",
                (key,),
            )
            self.assertEqual(cur.fetchone(), ("active", "warning", 1))

        critical = {
            "key": key, "severity": "critical",
            "payload": {
                "status": "degraded", "expired_leases": 1,
                "oldest_queued_age_seconds": 900,
                "degraded_active_endpoints": 1, "security_failures_24h": 1,
            },
        }
        sync_operational_alert_state(self.dsn, [critical])
        sync_operational_alert_state(self.dsn, [])
        sync_operational_alert_state(self.dsn, [critical])
        sync_operational_alert_state(self.dsn, [])

        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT event_type FROM operational_alert_events
                    WHERE alert_key=%s ORDER BY created_at,id""",
                (key,),
            )
            self.assertEqual(
                [row[0] for row in cur.fetchall()],
                ["opened", "severity_changed", "resolved", "reopened", "resolved"],
            )
            cur.execute(
                "SELECT status,occurrence_count FROM operational_alerts WHERE alert_key=%s",
                (key,),
            )
            self.assertEqual(cur.fetchone(), ("resolved", 3))
            with self.assertRaises(psycopg.errors.RaiseException):
                cur.execute(
                    "UPDATE operational_alert_events SET severity='high' WHERE alert_key=%s",
                    (key,),
                )

    def test_backup_health_alert_is_durable_and_resolves_after_recovery(self):
        key = f"stage46_backup_{uuid4().hex}"
        missing_snapshot = {
            "status": "degraded",
            "degradation_reasons": ["backup_missing"],
            "queue": {},
            "degraded_active_endpoints": 0,
            "security_failures_24h": 0,
            "backup": {"status": "missing", "age_seconds": 0, "size_bytes": 0},
        }
        alerts = build_operational_alerts(missing_snapshot)
        self.assertEqual(len(alerts), 1)
        alerts[0]["key"] = key
        self.assertEqual(sync_operational_alert_state(self.dsn, alerts), 1)
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT status,severity,payload->>'backup_missing' FROM operational_alerts WHERE alert_key=%s",
                (key,),
            )
            self.assertEqual(cur.fetchone(), ("active", "critical", "1"))

        self.assertEqual(sync_operational_alert_state(self.dsn, []), 0)
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT status FROM operational_alerts WHERE alert_key=%s",
                (key,),
            )
            self.assertEqual(cur.fetchone()[0], "resolved")
            cur.execute(
                "SELECT event_type FROM operational_alert_events WHERE alert_key=%s ORDER BY created_at,id",
                (key,),
            )
            self.assertEqual([row[0] for row in cur.fetchall()], ["opened", "resolved"])

    def test_backup_directory_conditions_flow_into_real_health_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            backup_dir = Path(directory)
            missing = collect_health(
                self.dsn, backup_dir=backup_dir, max_backup_age_seconds=129600
            )
            self.assertEqual(missing["backup"]["status"], "missing")
            self.assertIn("backup_missing", missing["degradation_reasons"])

            created = datetime.now(timezone.utc) - timedelta(hours=48)
            name = "sam2-" + created.strftime("%Y%m%dT%H%M%S%fZ") + ".dump"
            archive = backup_dir / name
            content = b"synthetic-archive-for-health-integration-only"
            archive.write_bytes(content)
            manifest_path = archive.with_name(name + ".json")
            manifest_path.write_text(json.dumps({
                "format": "postgresql-custom",
                "created_at": created.isoformat(),
                "file": name,
                "sha256": hashlib.sha256(content).hexdigest(),
                "size_bytes": len(content),
            }))
            stale = collect_health(
                self.dsn, backup_dir=backup_dir, max_backup_age_seconds=129600
            )
            self.assertEqual(stale["backup"]["status"], "ok")
            self.assertIn("backup_stale", stale["degradation_reasons"])

            archive.write_bytes(b"tampered-archive")
            invalid = collect_health(
                self.dsn, backup_dir=backup_dir, max_backup_age_seconds=129600
            )
            self.assertEqual(invalid["backup"]["status"], "invalid")
            self.assertIn("backup_integrity_failure", invalid["degradation_reasons"])

    def test_backup_storage_capacity_alerts_persist_and_resolve(self):
        snapshot = {
            "status": "degraded",
            "degradation_reasons": ["backup_storage_low_space", "backup_storage_low_inodes"],
            "queue": {},
            "backup": {"status": "ok", "age_seconds": 60, "size_bytes": 100},
            "backup_storage": {
                "status": "low_space_and_inodes",
                "free_bytes": 2048,
                "free_percent": 2.0,
                "free_inodes_percent": 1.0,
            },
        }
        alerts = build_operational_alerts(snapshot)
        suffix = uuid4().hex
        for alert in alerts:
            alert["key"] = f"stage47_{alert['key']}_{suffix}"
        self.assertEqual(sync_operational_alert_state(self.dsn, alerts), 2)
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT alert_key,status,severity,
                          payload->>'backup_storage_free_bytes',
                          payload->>'backup_storage_free_percent',
                          payload->>'backup_storage_free_inodes_percent'
                     FROM operational_alerts
                    WHERE alert_key LIKE %s ORDER BY alert_key""",
                (f"stage47_%_{suffix}",),
            )
            rows = cur.fetchall()
            self.assertEqual(len(rows), 2)
            for row in rows:
                self.assertEqual(row[1:3], ("active", "warning"))
                self.assertEqual(row[3:], ("2048", "2.0", "1.0"))

        self.assertEqual(sync_operational_alert_state(self.dsn, []), 0)
        with psycopg.connect(self.dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) FROM operational_alerts WHERE alert_key LIKE %s AND status='resolved'",
                (f"stage47_%_{suffix}",),
            )
            self.assertEqual(cur.fetchone()[0], 2)

    def test_prometheus_exporter_uses_real_health_snapshot_without_private_data(self):
        with patch.dict(os.environ, {"SAM_METRICS_DATABASE_URL": self.metrics_dsn}, clear=False):
            snapshot = collect_metrics_health_from_environment()
        rendered = render_prometheus(snapshot)
        self.assertIn("sam2_health_healthy", rendered)
        self.assertIn("sam2_collection_queued_runs", rendered)
        self.assertNotIn(self.dsn, rendered)
        self.assertNotIn("endpoint_url", rendered)
        self.assertNotIn("password", rendered)
        self.assertNotIn("/var/lib/sam2", rendered)

    def test_health_alert_builder_emits_only_fixed_counter_payload(self):
        snapshot = {
            "status": "degraded",
            "degradation_reasons": ["expired_leases", "collection_security_failures"],
            "queue": {"expired_leases": 2, "oldest_queued_age_seconds": 800},
            "degraded_active_endpoints": 1,
            "security_failures_24h": 3,
        }
        alerts = build_operational_alerts(snapshot)
        self.assertEqual({a["key"] for a in alerts},
                         {"expired_leases", "collection_security_failures"})
        for alert in alerts:
            self.assertEqual(
                set(alert["payload"]),
                {"status", "expired_leases", "oldest_queued_age_seconds",
                 "degraded_active_endpoints", "security_failures_24h",
                 "backup_age_seconds", "backup_missing", "backup_integrity_failures"},
            )


if __name__ == "__main__":
    unittest.main()
