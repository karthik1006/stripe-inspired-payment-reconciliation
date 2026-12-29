CREATE VIEW ledger AS
SELECT id,day,pence FROM invoices WHERE reason='';
CREATE VIEW conflicts AS
SELECT id FROM events GROUP BY id HAVING count(distinct day)>1 OR count(distinct pence)>1
UNION
SELECT id FROM events WHERE event IN
 (SELECT event FROM events GROUP BY event HAVING count(distinct id)>1);
CREATE VIEW clean AS
SELECT DISTINCT id,day,pence FROM events WHERE id NOT IN (SELECT id FROM conflicts);
CREATE VIEW discrepancies AS
SELECT 'missing or changed' issue,* FROM (SELECT * FROM ledger EXCEPT SELECT * FROM clean)
UNION ALL SELECT 'unexpected or changed',* FROM (SELECT * FROM clean EXCEPT SELECT * FROM ledger);
CREATE VIEW daily AS
WITH amounts AS (
 SELECT day,pence expected,0 raw,0 corrected,0 deliveries,1 objects FROM ledger
 UNION ALL SELECT day,0,pence,0,1,0 FROM events
 UNION ALL SELECT day,0,0,pence,0,0 FROM clean)
SELECT day,sum(expected) expected,sum(raw) raw,sum(corrected) corrected,
 sum(deliveries) deliveries,sum(objects) objects,sum(corrected-expected) variance
FROM amounts GROUP BY day ORDER BY day;
