# Data Incident Playbook

## Severity
A severity 2 incident applies when a gold data product misses SLA or finance dashboards show materially incorrect revenue. A severity 3 incident applies when silver is late but downstream dashboards are not yet breached.

## Communication
The on-call engineer posts status in the data incidents channel, links the failed Airflow DAG, and names the impacted data product.

## Resolution Checklist
Identify the failing layer, isolate bad records, stop downstream publish if quality gates fail, document the root cause, and add or update a regression check before closing the incident.

## Postmortem
A postmortem is required for severity 1 or 2 incidents. Include timeline, blast radius, root cause, detection gap, and prevention action items.
