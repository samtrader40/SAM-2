# Backup Storage Capacity Monitoring & Retention Guardrails

## Scope and safety boundary

Stage 47 adds read-only monitoring of the filesystem that contains SAM-2 logical backups. It reports available bytes, available percentage, and available inode percentage, then records capacity warnings or critical inspection failures through the existing PostgreSQL operational-alert lifecycle.

The healthcheck never creates, deletes, prunes, resizes, remounts, or migrates storage. It does not change Stage 45 retention behavior. No external notification, live source collection, or Telegram publishing is enabled.

## Detection inputs and defaults

The `sam2-healthcheck` command inspects the filesystem containing `SAM_BACKUP_DIR` (default `/var/lib/sam2/backups`) using `statvfs`; it does not recursively walk the backup directory.

| Environment variable | Default | Meaning |
|---|---:|---|
| `SAM_HEALTH_MIN_BACKUP_FREE_BYTES` | 5 GiB | Minimum available bytes |
| `SAM_HEALTH_MIN_BACKUP_FREE_PERCENT` | 10% | Minimum available filesystem percentage |
| `SAM_HEALTH_MIN_BACKUP_FREE_INODES_PERCENT` | 5% | Minimum available inode percentage |

The free-byte and free-percent limits are independent: crossing either one triggers a low-space warning. Inode pressure is reported separately. A filesystem that does not expose inode totals omits the inode percentage rather than fabricating a value.

## Health states and alert severities

| Condition | Health reason | Severity |
|---|---|---|
| Free bytes or free percentage below configured threshold | `backup_storage_low_space` | Warning |
| Available inode percentage below configured threshold | `backup_storage_low_inodes` | Warning |
| Both disk and inode thresholds crossed | Both reasons | Warning |
| Filesystem capacity cannot be inspected | `backup_storage_unavailable` | Critical |
| Backup directory is a symlink or not a directory | `backup_storage_invalid` | Critical |

A missing directory remains the Stage 46 `backup_missing` condition; it does not create a duplicate storage-unavailable alert. The output includes only numeric capacity values and a fixed status. It never includes directory paths, mount names, device identifiers, or raw operating-system errors.

## Durable alert data

Migration `0028_backup_storage_capacity_alerts.sql` adds these allowlisted numeric fields to the operational-alert payload:

- `backup_storage_free_bytes`
- `backup_storage_free_percent`
- `backup_storage_free_inodes_percent` (only when the filesystem reports inode totals)

The database rejects negative counters, percentages above 100, and unapproved payload fields. Existing append-only alert event history and resolve/reopen lifecycle remain unchanged.

## Operational guidance

Capacity warnings are internal database alert state only. The system does not send an external notification and does not automatically delete backups to recover space. Operators must inspect the alert and storage destination, confirm the approved retention policy, and perform any cleanup manually under the backup runbook.

Do not treat a percentage threshold as a complete capacity plan. Choose the byte floor based on expected backup growth, temporary dump overhead, restore staging needs, filesystem reserve, and off-host replication strategy. The 5 GiB / 10% / 5% values are implementation defaults, not an approved organizational capacity policy.

## Verification

Unit tests use synthetic `statvfs` responses to cover healthy capacity, low disk space, low inode availability, and unavailable filesystems. PostgreSQL smoke tests verify safe capacity counters and reject percentages above 100 or private directory fields. The complete PostgreSQL 16 integration, backup creation, and isolated restore CI suite remains required.

## Remaining production gates

- Approve filesystem capacity thresholds from measured backup growth and restore staging needs.
- Confirm the healthcheck runs on the same host or namespace as the backup mount.
- Configure external monitoring/notification delivery and an operator owner; this stage only persists internal alert state.
- Approve encrypted, access-controlled, preferably off-host backup storage and retention policy.
- Complete an operator-led staging restore drill and document RPO/RTO.

No source collection or Telegram publishing is enabled.
