-- Run once in an EMPTY dedicated MigrationLab database; no customer data.
USE [MigrationLab];
GO
SET XACT_ABORT ON;
IF DB_NAME() <> N'MigrationLab' THROW 50000, 'Unexpected database', 1;
GO
CREATE SCHEMA miglab;
GO
BEGIN TRANSACTION;
CREATE TABLE miglab.customers (
    customer_id bigint NOT NULL PRIMARY KEY,
    customer_name nvarchar(100) NOT NULL,
    notes nvarchar(200) NULL,
    created_at datetime2(0) NOT NULL
);
CREATE TABLE miglab.orders (
    order_id bigint IDENTITY(1,1) NOT NULL PRIMARY KEY,
    customer_id bigint NOT NULL REFERENCES miglab.customers(customer_id),
    amount decimal(12,2) NOT NULL CHECK (amount >= 0),
    status varchar(20) NOT NULL,
    created_at datetime2(0) NOT NULL
);
CREATE TABLE miglab.migration_marker (
    marker_id bigint NOT NULL PRIMARY KEY,
    label nvarchar(100) NOT NULL
);
COMMIT;
GO
