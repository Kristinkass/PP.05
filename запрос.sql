INSERT INTO pp5.Заказчики 
    (наименование, инн, адрес, телефон, является_продавцом, является_покупателем)
SELECT 
    t.name,
    t.inn,
    t.addres,
    t.phone,
    t.salesman,
    t.buyer
FROM jsonb_to_recordset(
$$
$$::jsonb) AS t(
    id TEXT,
    name TEXT,
    inn TEXT,
    addres TEXT,
    phone TEXT,
    salesman BOOLEAN,
    buyer BOOLEAN
);
