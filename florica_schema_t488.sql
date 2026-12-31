-- Полная схема БД PostgreSQL эскроу-системы Florica (задача t488).
-- Деньги — в минимальных единицах BIGINT (бань); сплит в bps; двойная запись.

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =====================================================================
-- 1. Роли и пользователи
-- =====================================================================
CREATE TABLE roles (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT
);

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    role_id INT REFERENCES roles(id) ON DELETE RESTRICT,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================================
-- 2. Исполнители
-- =====================================================================
CREATE TABLE contractors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    category VARCHAR(100) NOT NULL,
    company_name VARCHAR(255),
    bio TEXT,
    rating NUMERIC(3,2) DEFAULT 5.00,
    is_approved BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================================
-- 3. Заказы (сумма — в банях)
-- =====================================================================
CREATE TABLE orders (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id UUID REFERENCES users(id) ON DELETE SET NULL,
    contractor_id UUID REFERENCES contractors(id) ON DELETE SET NULL,
    order_type VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'created',
    total_amount_bani BIGINT NOT NULL CHECK (total_amount_bani > 0),
    currency VARCHAR(3) DEFAULT 'MDL',
    delivery_address TEXT,
    scheduled_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================================
-- 4. Эскроу-счета (только общая сумма + статус; сплит — в allocations)
-- =====================================================================
CREATE TABLE escrow_accounts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE UNIQUE,
    amount_held_bani BIGINT NOT NULL CHECK (amount_held_bani > 0),
    status VARCHAR(50) NOT NULL DEFAULT 'held',  -- 'held','released','refunded','disputed'
    funded_at TIMESTAMP WITH TIME ZONE,
    released_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================================
-- 5. Версионируемые правила сплита (сумма = 10 000 bps)
-- =====================================================================
CREATE TABLE split_rules (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    version INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE split_rule_items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    split_rule_id UUID REFERENCES split_rules(id) ON DELETE CASCADE,
    participant_key VARCHAR(50) NOT NULL,
    share_bps INT NOT NULL CHECK (share_bps >= 0),
    is_rounding_sink BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================================
-- 6. Платёжные транзакции (идемпотентность + бань)
-- =====================================================================
CREATE TABLE payment_transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    idempotency_key VARCHAR(255) UNIQUE NOT NULL,
    gateway_reference VARCHAR(255),
    amount_bani BIGINT NOT NULL CHECK (amount_bani > 0),
    currency VARCHAR(3) DEFAULT 'MDL',
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================================
-- 7. Распределение сплита (заполняется триггером)
-- =====================================================================
CREATE TABLE order_split_allocations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    participant_key VARCHAR(50) NOT NULL,
    share_bps INT NOT NULL,
    amount_bani BIGINT NOT NULL CHECK (amount_bani >= 0),
    is_rounding_sink BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================================
-- 8. Отчёты качества (фото/видео, акты)
-- =====================================================================
CREATE TABLE order_reports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    contractor_id UUID REFERENCES contractors(id) ON DELETE CASCADE,
    photo_urls TEXT[] NOT NULL,
    actor_statement TEXT,
    client_approved BOOLEAN DEFAULT NULL,
    coordinator_approved BOOLEAN DEFAULT FALSE,
    submitted_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    approved_at TIMESTAMP WITH TIME ZONE
);

-- =====================================================================
-- 9. Партнёрская программа
-- =====================================================================
CREATE TABLE partner_referrals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    partner_id UUID REFERENCES users(id) ON DELETE CASCADE,
    referred_client_id UUID REFERENCES users(id) ON DELETE CASCADE,
    commission_share_percent NUMERIC(5,2) DEFAULT 2.50,
    total_earned NUMERIC(12,2) DEFAULT 0.00,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =====================================================================
-- 10. Неизменяемый реестр двойной записи (debit = credit)
-- =====================================================================
CREATE TABLE ledger_transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE ledger_entries (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    ledger_transaction_id UUID REFERENCES ledger_transactions(id) ON DELETE CASCADE,
    account_key VARCHAR(50) NOT NULL,
    debit_bani BIGINT NOT NULL DEFAULT 0 CHECK (debit_bani >= 0),
    credit_bani BIGINT NOT NULL DEFAULT 0 CHECK (credit_bani >= 0),
    CHECK (debit_bani + credit_bani > 0)
);

-- =====================================================================
-- 11. Выплаты участникам
-- =====================================================================
CREATE TABLE payouts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    order_id UUID REFERENCES orders(id) ON DELETE CASCADE,
    participant_key VARCHAR(50) NOT NULL,
    recipient_id UUID,
    amount_bani BIGINT NOT NULL CHECK (amount_bani > 0),
    status VARCHAR(50) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP WITH TIME ZONE
);

-- =====================================================================
-- 12. Триггер авто-расчёта сплита (остаток → is_rounding_sink)
-- =====================================================================
CREATE OR REPLACE FUNCTION fn_auto_split_on_payment() RETURNS TRIGGER AS $$
DECLARE
    rule_id UUID;
    v_others BIGINT;
BEGIN
    IF NEW.status = 'succeeded' THEN
        SELECT id INTO rule_id FROM split_rules WHERE is_active ORDER BY version DESC LIMIT 1;

        -- доли всех участников, кроме rounding sink
        INSERT INTO order_split_allocations (order_id, participant_key, share_bps, amount_bani, is_rounding_sink)
        SELECT NEW.order_id, i.participant_key, i.share_bps,
               (NEW.amount_bani * i.share_bps) / 10000, FALSE
        FROM split_rule_items i
        WHERE i.split_rule_id = rule_id AND NOT i.is_rounding_sink;

        -- сумма остальных долей
        SELECT COALESCE(SUM(amount_bani), 0) INTO v_others
        FROM order_split_allocations WHERE order_id = NEW.order_id;

        -- rounding sink получает остаток (amount - сумма остальных)
        INSERT INTO order_split_allocations (order_id, participant_key, share_bps, amount_bani, is_rounding_sink)
        SELECT NEW.order_id, i.participant_key, i.share_bps,
               NEW.amount_bani - v_others, TRUE
        FROM split_rule_items i
        WHERE i.split_rule_id = rule_id AND i.is_rounding_sink;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_auto_split_on_payment
AFTER UPDATE OF status ON payment_transactions
FOR EACH ROW
WHEN (OLD.status IS DISTINCT FROM NEW.status)
EXECUTE FUNCTION fn_auto_split_on_payment();

-- =====================================================================
-- 13. Процедура релиза эскроу и распределения
-- =====================================================================
CREATE OR REPLACE PROCEDURE release_escrow_and_distribute(p_order_id UUID) AS $$
DECLARE
    v_total BIGINT;
    v_florist BIGINT;
    v_supplier BIGINT;
    v_logistics BIGINT;
    v_platform BIGINT;
    v_ledger UUID;
BEGIN
    SELECT amount_bani INTO v_total FROM payment_transactions
    WHERE order_id = p_order_id AND status = 'succeeded' LIMIT 1;

    SELECT COALESCE(SUM(CASE WHEN participant_key = 'florist' THEN amount_bani END), 0),
           COALESCE(SUM(CASE WHEN participant_key = 'supplier' THEN amount_bani END), 0),
           COALESCE(SUM(CASE WHEN participant_key IN ('logistics_driver','logistics_cold_chain') THEN amount_bani END), 0),
           COALESCE(SUM(CASE WHEN participant_key IN ('platform_net','partner_reserve_fund') THEN amount_bani END), 0)
    INTO v_florist, v_supplier, v_logistics, v_platform
    FROM order_split_allocations WHERE order_id = p_order_id;

    INSERT INTO ledger_transactions (order_id, type) VALUES (p_order_id, 'escrow_release')
    RETURNING id INTO v_ledger;

    INSERT INTO ledger_entries (ledger_transaction_id, account_key, debit_bani, credit_bani) VALUES
        (v_ledger, 'escrow_held', 0, v_total),
        (v_ledger, 'florist_payable', v_florist, 0),
        (v_ledger, 'supplier_payable', v_supplier, 0),
        (v_ledger, 'logistics_payable', v_logistics, 0),
        (v_ledger, 'platform_revenue', v_platform, 0);

    INSERT INTO payouts (order_id, participant_key, amount_bani) VALUES
        (p_order_id, 'florist', v_florist),
        (p_order_id, 'supplier', v_supplier),
        (p_order_id, 'logistics', v_logistics);

    UPDATE escrow_accounts SET status = 'released', released_at = CURRENT_TIMESTAMP
    WHERE order_id = p_order_id;
END;
$$ LANGUAGE plpgsql;

-- =====================================================================
-- 14. Сид: правило сплита t488 (38/30/18/14; логистика 8+10)
-- =====================================================================
INSERT INTO split_rules (version, name, is_active) VALUES (1, 't488 core split', TRUE);

INSERT INTO split_rule_items (split_rule_id, participant_key, share_bps, is_rounding_sink)
SELECT id, 'florist', 3800, FALSE FROM split_rules WHERE version = 1;
INSERT INTO split_rule_items (split_rule_id, participant_key, share_bps, is_rounding_sink)
SELECT id, 'supplier', 3000, FALSE FROM split_rules WHERE version = 1;
INSERT INTO split_rule_items (split_rule_id, participant_key, share_bps, is_rounding_sink)
SELECT id, 'logistics_driver', 800, FALSE FROM split_rules WHERE version = 1;
INSERT INTO split_rule_items (split_rule_id, participant_key, share_bps, is_rounding_sink)
SELECT id, 'logistics_cold_chain', 1000, FALSE FROM split_rules WHERE version = 1;
INSERT INTO split_rule_items (split_rule_id, participant_key, share_bps, is_rounding_sink)
SELECT id, 'partner_reserve_fund', 300, FALSE FROM split_rules WHERE version = 1;
INSERT INTO split_rule_items (split_rule_id, participant_key, share_bps, is_rounding_sink)
SELECT id, 'platform_net', 1100, TRUE FROM split_rules WHERE version = 1;
