-- One row per successful export preceded by >=3 distinct restricted reads.
-- Window: [export - W, export). Same actor AND device AND session. Case-sensitive.
WITH e AS (SELECT DISTINCT * FROM events),           -- identical repeats are one event
t AS (SELECT *, CAST(strftime('%s', utc) AS INTEGER) AS s FROM e),
m AS (
  SELECT x.event_id AS export_id, x.utc AS export_utc, x.actor, x.device, x.session,
         COUNT(DISTINCT r.object_id) AS distinct_docs, x.s AS xs
  FROM t x
  JOIN t r ON r.actor = x.actor AND r.device = x.device AND r.session = x.session
          AND r.action = 'read' AND r.result = 'success'
          AND r.s >= x.s - :window_seconds AND r.s < x.s
  JOIN catalog c ON c.object_id = r.object_id AND c.sensitivity = 'restricted'
  WHERE x.action = 'export' AND x.result = 'success'
  GROUP BY x.event_id, x.utc, x.actor, x.device, x.session, x.s
  HAVING COUNT(DISTINCT r.object_id) >= 3
)
SELECT export_id, export_utc, actor, device, session, distinct_docs,
  CASE WHEN EXISTS (                                  -- EXISTS: overlapping tickets cannot duplicate rows
    SELECT 1 FROM changes k
    WHERE k.state = 'approved' AND k.actor = m.actor AND k.device = m.device AND k.session = m.session
      AND CAST(strftime('%s', k.valid_from) AS INTEGER) <= m.xs
      AND m.xs < CAST(strftime('%s', k.valid_until) AS INTEGER)
  ) THEN 'suppressed' ELSE 'review' END AS disposition
FROM m ORDER BY export_id;
