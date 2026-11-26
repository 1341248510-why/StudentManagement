from jinja2.nodes import FromImport

SECECT * FROM ORDERS WHERE PRICE >(SRLRCT AVG(PRICE) FROM ORDERS);
SELECT name FROM users WHERE id IN (SECECT users_id from orders )

SELECT name FROM users u
WHERE NOT EXIST(SELECT 1 From)
