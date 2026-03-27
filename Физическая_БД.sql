CREATE SCHEMA IF NOT EXISTS pp5;
SET search_path TO pp5, public;
-- 1. Заказчики
CREATE TABLE pp5.Заказчики (
    id_заказчика SERIAL PRIMARY KEY,
    наименование VARCHAR(200) NOT NULL,
    инн VARCHAR(12) CHECK (инн ~ '^[0-9]{10,12}$'),
    адрес VARCHAR(300),
    телефон VARCHAR(20) CHECK (телефон ~ '^+?[0-9 ()-]{7,18}$'),
    является_продавцом BOOLEAN NOT NULL DEFAULT FALSE,
    является_покупателем BOOLEAN NOT NULL DEFAULT FALSE,
    CONSTRAINT chk_хотя_бы_одна_роль
        CHECK (является_продавцом OR является_покупателем)
);
-- 2. Продукция
CREATE TABLE pp5.Продукция (
    id_продукции SERIAL PRIMARY KEY,
    наименование VARCHAR(200) NOT NULL,
    код_маркировки VARCHAR(50) UNIQUE,
    единица_измерения VARCHAR(10) NOT NULL DEFAULT 'шт',
    цена NUMERIC(12,2) CHECK (цена >= 0),
    цена_реализации NUMERIC(12,2) CHECK (цена_реализации >= 0)
);
-- 3. Материалы
CREATE TABLE pp5.Материалы (
    id_материала SERIAL PRIMARY KEY,
    наименование VARCHAR(200) NOT NULL,
    код_маркировки VARCHAR(50) UNIQUE,
    единица_измерения VARCHAR(10) NOT NULL DEFAULT 'кг',
    цена NUMERIC(12,2) CHECK (цена >= 0)
);
-- 4. Спецификации
CREATE TABLE pp5.Спецификации (
    id_спецификации SERIAL PRIMARY KEY,
    id_продукции INTEGER NOT NULL,
    наименование VARCHAR(200) NOT NULL,
    дата_утверждения DATE,
    CONSTRAINT fk_спец_продукция
        FOREIGN KEY (id_продукции)
        REFERENCES Продукция(id_продукции)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);
-- 5. Состав_Спецификации
CREATE TABLE pp5.Состав_Спецификации (
    id_записи SERIAL PRIMARY KEY,
    id_спецификации INTEGER NOT NULL,
    id_материала INTEGER NOT NULL,
    количество NUMERIC(12,4) NOT NULL CHECK (количество > 0),
    CONSTRAINT fk_состав_спец
        FOREIGN KEY (id_спецификации)
        REFERENCES Спецификации(id_спецификации)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_состав_материал
        FOREIGN KEY (id_материала)
        REFERENCES Материалы(id_материала)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT uq_спецификация_материал
        UNIQUE (id_спецификации, id_материала)
);
-- 6. Заказы (заказы покупателей)
CREATE TABLE pp5.Заказы (
    id_заказа SERIAL PRIMARY KEY,
    дата DATE NOT NULL DEFAULT CURRENT_DATE,
    номер VARCHAR(30) NOT NULL UNIQUE,
    id_заказчика INTEGER NOT NULL,
    итого_сумма NUMERIC(14,2) NOT NULL DEFAULT 0 CHECK (итого_сумма >= 0),
    статус VARCHAR(30) NOT NULL
        DEFAULT 'Новый'
        CHECK (статус IN ('Новый', 'В работе', 'Отгружен', 'Оплачен', 'Отменён')),
    CONSTRAINT fk_заказ_заказчик
        FOREIGN KEY (id_заказчика)
        REFERENCES Заказчики(id_заказчика)
        ON UPDATE CASCADE ON DELETE RESTRICT
);
-- 7. Состав_Заказа
CREATE TABLE pp5.Состав_Заказа (
    id_составаЗ SERIAL PRIMARY KEY,
    id_заказа INTEGER NOT NULL,
    id_продукции INTEGER NOT NULL,
    количество INTEGER NOT NULL CHECK (количество > 0),
    цена NUMERIC(12,2) NOT NULL CHECK (цена >= 0),
    сумма NUMERIC(14,2) NOT NULL GENERATED ALWAYS AS ("количество" * "цена") STORED,
    CONSTRAINT fk_составз_заказ
        FOREIGN KEY (id_заказа)
        REFERENCES Заказы(id_заказа)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_составз_продукция
        FOREIGN KEY (id_продукции)
        REFERENCES Продукция(id_продукции)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT uq_заказ_продукция
        UNIQUE (id_заказа, id_продукции)
);
-- 8. Производство
CREATE TABLE pp5.Производство (
    id_производства SERIAL PRIMARY KEY,
    дата DATE NOT NULL DEFAULT CURRENT_DATE,
    номер VARCHAR(30) NOT NULL UNIQUE,
    id_продукции INTEGER NOT NULL,
    количество_произведено NUMERIC(12,3) NOT NULL CHECK (количество_произведено > 0),
    CONSTRAINT fk_произв_продукция
        FOREIGN KEY (id_продукции)
        REFERENCES Продукция(id_продукции)
        ON UPDATE CASCADE ON DELETE RESTRICT
);
-- 9. Состав_Производства
CREATE TABLE pp5.Состав_Производства (
    id_составаП SERIAL PRIMARY KEY,
    id_производства INTEGER NOT NULL,
    id_материала INTEGER NOT NULL,
    количество_использовано NUMERIC(12,4) NOT NULL CHECK (количество_использовано > 0),
    CONSTRAINT fk_состп_производство
        FOREIGN KEY (id_производства)
        REFERENCES Производство(id_производства)
        ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT fk_состп_материал
        FOREIGN KEY (id_материала)
        REFERENCES Материалы(id_материала)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT uq_производство_материал
        UNIQUE (id_производства, id_материала)
);
INSERT INTO pp5.Заказчики (наименование, инн, адрес, телефон, является_продавцом, является_покупателем)
VALUES
    ('ООО "Поставка"', NULL, 'г.Пятигорск', '+79198634592', true, true),
    ('ООО "Кинотеатр Квант"', '26320045123', 'г. Железноводск, ул. Мира, 123', '+79884581555', true, false),
    ('ООО "Новый JDTO"', '26320045111', 'г. Железноводсу', '+79884581555', true, false),
    ('ООО "Ромашка"', '4140784214', 'г. Омск, ул. Строителей, 294', '+79882584546', false, true),
    ('ООО "Ипподром"', '5874045632', 'г. Уфа, ул. Набережная, 37', '+79627486389', true, true),
    ('ООО "Ассоль"', '2629011278', 'г. Калуга, ул. Пушкина, 94', '+79184572398', false, true);
-- 10. Пользователи
CREATE TABLE pp5.Пользователи (
    id_пользователя SERIAL PRIMARY KEY,
    логин VARCHAR(50) NOT NULL UNIQUE,
    пароль VARCHAR(255) NOT NULL,
    роль VARCHAR(20) NOT NULL
        CHECK (роль IN ('Администратор', 'Пользователь')),
    заблокирован BOOLEAN NOT NULL DEFAULT FALSE,
    неудачные_попытки INTEGER NOT NULL DEFAULT 0,
    дата_последней_попытки TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_роль CHECK (роль IN ('Администратор', 'Пользователь'))
);
INSERT INTO pp5.Пользователи (логин, пароль, роль) VALUES
('admin', 'admin123', 'Администратор'),
('user', 'user123', 'Пользователь'),
('manager', 'manager123', 'Пользователь')